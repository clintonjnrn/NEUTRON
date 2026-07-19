"""
Tiered Memory Architecture for NEUTRON AI
==========================================
- Working:   Current turn only (not stored)
- Short-term: Recent conversation (sliding window, ~8 turns)
- Long-term:  Important facts, summaries, user preferences (semantic retrieval)
- Episodic:   Past session summaries (loaded on startup)

Algorithm: 4-tier memory with dynamic retrieval and hybrid scoring.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


# ============================================================
# 1. DATA STRUCTURES
# ============================================================

@dataclass
class MemoryEntry:
    content: str
    timestamp: float
    importance: float        # 0.0 to 1.0
    memory_type: str         # 'fact', 'summary', 'interaction', 'preference'
    embedding: Optional[List[float]] = None
    access_count: int = 0
    source: str = "user"     # 'user' or 'system'

    def touch(self):
        self.access_count += 1
        return self

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


# ============================================================
# 2. CORE MEMORY SYSTEM
# ============================================================

class ChatterbotMemory:
    """
    Tiered memory architecture:
    - Working: Current turn only (not stored)
    - Short-term: Recent conversation (sliding window, ~10 turns)
    - Long-term: Important facts, summaries, user preferences (semantic retrieval)
    - Episodic: Past session summaries (loaded on startup)
    """

    def __init__(self,
                 embedding_dim: int = 384,
                 max_short_turns: int = 8,
                 max_short_tokens: int = 1200,
                 summarize_trigger: int = 6,
                 long_term_topk: int = 6,
                 memory_file: Optional[str] = "bot_memory.json"):

        self.embedding_dim = embedding_dim
        self.max_short_turns = max_short_turns
        self.max_short_tokens = max_short_tokens
        self.summarize_trigger = summarize_trigger
        self.long_term_topk = long_term_topk
        self.memory_file = memory_file

        # Memory tiers
        self.short_term: List[MemoryEntry] = []
        self.long_term: List[MemoryEntry] = []
        self.episodic: List[MemoryEntry] = []      # Past session summaries

        # Load persistent memory if exists
        if memory_file and Path(memory_file).exists():
            self._load()

        # Importance decay config
        self.decay_half_life = 24 * 7              # 1 week half-life in hours

        # Compatibility: track the last user message for add_exchange pairing
        self._last_user_msg: Optional[str] = None

    # --------------------------------------------------------
    # EMBEDDING (Replace with sentence-transformers in prod)
    # --------------------------------------------------------

    def _embed(self, text: str) -> np.ndarray:
        """
        Production: Replace with sentence-transformers:
          from sentence_transformers import SentenceTransformer
          model = SentenceTransformer('all-MiniLM-L6-v2')
          return model.encode(text)
        """
        # Deterministic mock embedding for standalone use
        np.random.seed(abs(hash(text)) % (2**32))
        vec = np.random.randn(self.embedding_dim).astype(np.float32)
        return vec / np.linalg.norm(vec)

    def _cosine_sim(self, a: np.ndarray, b: np.ndarray) -> float:
        return float(np.dot(a, b))

    # --------------------------------------------------------
    # FACT EXTRACTION (Lightweight, no LLM needed)
    # --------------------------------------------------------

    def _extract_facts(self, text: str) -> List[Tuple[str, float]]:
        """
        Extract declarative facts from user messages using patterns.
        Returns list of (fact_string, importance_score).
        """
        facts = []
        t = text.lower()

        # High-importance patterns (identity, preferences)
        high_patterns = [
            (r"(?i)my name is ([^\.!;,]+)", "User's name is {}"),
            (r"(?i)i am (\d+) years old", "User is {} years old"),
            (r"(?i)i work (?:at|for) ([^\.!;,]+)", "User works at {}"),
            (r"(?i)i live in ([^\.!;,]+)", "User lives in {}"),
            (r"(?i)my (?:favorite|fav) (\w+) is ([^\.!;,]+)", "User's favorite {} is {}"),
            (r"(?i)remind me (?:to|that) ([^\.!;,]+)", "Reminder: {}"),
            (r"(?i)i (?:like|love|enjoy) ([^\.!;,]+)", "User likes {}"),
            (r"(?i)i (?:hate|dislike|can't stand) ([^\.!;,]+)", "User dislikes {}"),
        ]

        for pattern, template in high_patterns:
            for match in re.findall(pattern, text):
                if isinstance(match, tuple):
                    fact = template.format(*match)
                else:
                    fact = template.format(match)
                facts.append((fact.strip(), 0.85))

        # Medium-importance patterns (events, states)
        med_patterns = [
            (r"(?i)i (?:have|got) ([^\.!;,]+)", "User has {}"),
            (r"(?i)i (?:feel|am feeling) ([^\.!;,]+)", "User feels {}"),
            (r"(?i)i (?:went to|visited) ([^\.!;,]+)", "User visited {}"),
            (r"(?i)i (?:plan to|will) ([^\.!;,]+)", "User plans to {}"),
        ]

        for pattern, template in med_patterns:
            for match in re.findall(pattern, text):
                if isinstance(match, tuple):
                    fact = template.format(*match)
                else:
                    fact = template.format(match)
                facts.append((fact.strip(), 0.65))

        # Deduplicate
        seen = set()
        unique = []
        for fact, imp in facts:
            key = fact.lower()
            if key not in seen:
                seen.add(key)
                unique.append((fact, imp))

        return unique

    # --------------------------------------------------------
    # MEMORY OPERATIONS
    # --------------------------------------------------------

    def add_exchange(self, role: str, text: str) -> None:
        """
        Compatibility layer: mimics the old `ConversationMemory.add_exchange` API
        so the existing engine code works without major refactoring.
        """
        text = text.strip()
        if not text:
            return

        now = time.time()

        if role == "user":
            self._last_user_msg = text

            # Store user portion in short-term
            self.short_term.append(MemoryEntry(
                content=f"User: {text}",
                timestamp=now,
                importance=0.3,
                memory_type='interaction',
                embedding=self._embed(text).tolist(),
                source='user'
            ))

            # Extract and store facts in long-term
            facts = self._extract_facts(text)
            for fact_text, importance in facts:
                if not self._is_duplicate(fact_text, threshold=0.92):
                    entry = MemoryEntry(
                        content=fact_text,
                        timestamp=now,
                        importance=importance,
                        memory_type='fact',
                        embedding=self._embed(fact_text).tolist(),
                        source='user'
                    )
                    self.long_term.append(entry)

        elif role == "assistant":
            self.short_term.append(MemoryEntry(
                content=f"Assistant: {text}",
                timestamp=now,
                importance=0.3,
                memory_type='interaction',
                embedding=self._embed(text).tolist(),
                source='system'
            ))

            # If we have a full pair, run summarization check
            if self._last_user_msg is not None:
                self._compress_if_needed()

            self._last_user_msg = None

        # Periodic save
        if self.memory_file and len(self.short_term) % 3 == 0:
            self._save()

    def add_interaction(self, user_msg: str, bot_msg: str):
        """
        Main entry point: process a user/bot exchange.
        1. Extract facts from user message
        2. Store interaction in short-term
        3. Summarize if short-term is full
        """
        now = time.time()

        # 1. Extract and store facts in long-term
        facts = self._extract_facts(user_msg)
        for fact_text, importance in facts:
            # Check for duplicates in long-term (fuzzy)
            if not self._is_duplicate(fact_text, threshold=0.92):
                entry = MemoryEntry(
                    content=fact_text,
                    timestamp=now,
                    importance=importance,
                    memory_type='fact',
                    embedding=self._embed(fact_text).tolist(),
                    source='user'
                )
                self.long_term.append(entry)

        # 2. Store raw interaction in short-term
        interaction = f"User: {user_msg}\nAssistant: {bot_msg}"
        self.short_term.append(MemoryEntry(
            content=interaction,
            timestamp=now,
            importance=0.3,
            memory_type='interaction',
            embedding=self._embed(interaction).tolist(),
            source='system'
        ))

        # 3. Trigger summarization if needed
        self._compress_if_needed()

        # 4. Periodic save
        if self.memory_file and len(self.short_term) % 3 == 0:
            self._save()

    def _is_duplicate(self, text: str, threshold: float = 0.92) -> bool:
        """Check if a semantically similar fact already exists."""
        emb = self._embed(text)
        for entry in self.long_term:
            if entry.embedding:
                sim = self._cosine_sim(emb, np.array(entry.embedding))
                if sim > threshold:
                    # Update timestamp and importance of existing
                    entry.timestamp = time.time()
                    entry.importance = max(entry.importance, 0.85)
                    return True
        return False

    def _compress_if_needed(self):
        """
        When short-term exceeds limits, compress oldest interactions
        into a summary and move to long-term.
        """
        # Estimate token count (1 token ≈ 0.75 words)
        total_words = sum(len(e.content.split()) for e in self.short_term)

        if len(self.short_term) > self.max_short_turns or total_words > self.max_short_tokens * 0.75:
            # Take oldest batch to summarize
            batch_size = min(self.summarize_trigger, len(self.short_term) // 2 + 1)
            to_compress = self.short_term[:batch_size]
            self.short_term = self.short_term[batch_size:]

            # Extractive summary: key sentences + topic inference
            combined = " ".join([e.content for e in to_compress])
            # Simple compression: keep first 150 chars + ellipsis
            # Production: use a real summarizer like BART-Tiny
            summary_text = f"Past conversation summary: {combined[:180]}..."

            summary = MemoryEntry(
                content=summary_text,
                timestamp=time.time(),
                importance=0.5,
                memory_type='summary',
                embedding=self._embed(summary_text).tolist(),
                source='system'
            )
            self.long_term.append(summary)

    # --------------------------------------------------------
    # RETRIEVAL ALGORITHM
    # --------------------------------------------------------

    def retrieve(self, query: str, top_k: int = None) -> List[MemoryEntry]:
        """
        Retrieve relevant memories using a hybrid scoring function:
        score = 0.5*semantic_similarity + 0.25*importance + 0.15*recency + 0.1*access_frequency
        """
        if top_k is None:
            top_k = self.long_term_topk

        query_emb = self._embed(query)
        now = time.time()
        scores = []

        # Search long-term + episodic
        candidates = self.long_term + self.episodic

        for entry in candidates:
            # Semantic similarity
            if entry.embedding:
                sim = self._cosine_sim(query_emb, np.array(entry.embedding))
            else:
                sim = 0.0

            # Recency decay (exponential)
            hours_ago = max((now - entry.timestamp) / 3600, 0.01)
            recency = float(np.exp(-hours_ago / self.decay_half_life))

            # Access boost (frequently used memories)
            access_boost = min(entry.access_count * 0.02, 0.15)

            # Composite score
            score = (0.50 * sim +
                     0.25 * entry.importance +
                     0.15 * recency +
                     0.10 * access_boost)

            scores.append((score, entry))

        # Sort and return top-k
        scores.sort(key=lambda x: x[0], reverse=True)
        results = [entry for _, entry in scores[:top_k]]

        # Update access metadata
        for entry in results:
            entry.touch()

        return results

    # --------------------------------------------------------
    # CONTEXT ASSEMBLY (The Prompt Builder)
    # --------------------------------------------------------

    def build_prompt_context(self,
                             current_message: str,
                             system_prompt: str,
                             max_context_tokens: int = 2500) -> Dict[str, Any]:
        """
        Assembles the final context for the LLM with token budgeting:
        - System prompt: ~15%
        - Long-term memory: ~35%
        - Short-term history: ~40%
        - Current message: ~10%
        """
        # Retrieve relevant long-term memories
        relevant_memories = self.retrieve(current_message)

        # Format sections
        long_term_str = "\n".join([f"• {e.content}" for e in relevant_memories]) if relevant_memories else ""
        short_term_str = "\n\n".join([e.content for e in self.short_term])

        # Token estimation (rough: 1 token ≈ 4 chars for English)
        def est_tokens(text: str) -> int:
            return max(len(text) // 4, 1)

        system_t = est_tokens(system_prompt)
        long_t = est_tokens(long_term_str)
        short_t = est_tokens(short_term_str)
        user_t = est_tokens(current_message)
        total = system_t + long_t + short_t + user_t

        # Truncate strategy if over budget
        budget = max_context_tokens
        if total > budget:
            # Priority: Keep system + user + long-term, truncate short-term middle
            available = budget - system_t - user_t - long_t
            if available < 0:
                # Even long-term is too much; truncate it
                long_term_str = long_term_str[:int(budget * 0.30 * 4)]
                available = budget - system_t - user_t - est_tokens(long_term_str)

            if short_t > available and self.short_term:
                # Truncate from middle: keep oldest context + most recent
                chars_allowed = max(available * 4, 100)
                all_short = short_term_str
                if len(all_short) > chars_allowed:
                    half = chars_allowed // 2
                    short_term_str = (all_short[:half] +
                                     "\n\n... [earlier chat omitted] ...\n\n" +
                                     all_short[-half:])

        return {
            "system": system_prompt,
            "long_term_memory": long_term_str,
            "conversation_history": short_term_str,
            "user_input": current_message,
            "memory_stats": {
                "long_term_entries": len(self.long_term),
                "short_term_entries": len(self.short_term),
                "retrieved_memories": len(relevant_memories)
            }
        }

    # --------------------------------------------------------
    # PERSISTENCE
    # --------------------------------------------------------

    def _save(self):
        if not self.memory_file:
            return
        data = {
            "long_term": [e.to_dict() for e in self.long_term],
            "episodic": [e.to_dict() for e in self.episodic],
            "metadata": {
                "last_save": time.time(),
                "total_facts": len([e for e in self.long_term if e.memory_type == 'fact'])
            }
        }
        try:
            dir_path = os.path.dirname(self.memory_file)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            with open(self.memory_file, 'w') as f:
                json.dump(data, f, indent=2)
        except OSError as exc:
            logger.warning("Failed to save memory to %s: %s", self.memory_file, exc)

    def _load(self):
        with open(self.memory_file, 'r') as f:
            data = json.load(f)
        self.long_term = [MemoryEntry.from_dict(d) for d in data.get("long_term", [])]
        self.episodic = [MemoryEntry.from_dict(d) for d in data.get("episodic", [])]

    def clear_short_term(self):
        """Call at end of session to summarize everything into episodic."""
        if self.short_term:
            combined = " ".join([e.content for e in self.short_term])
            summary = MemoryEntry(
                content=f"Session summary: {combined[:250]}...",
                timestamp=time.time(),
                importance=0.6,
                memory_type='summary',
                embedding=self._embed(combined).tolist(),
                source='system'
            )
            self.episodic.append(summary)
            self.short_term = []
            self._save()

    def get_stats(self) -> Dict:
        return {
            "short_term": len(self.short_term),
            "long_term": len(self.long_term),
            "episodic": len(self.episodic),
            "facts": len([e for e in self.long_term if e.memory_type == 'fact'])
        }

    # --------------------------------------------------------
    # COMPATIBILITY APIS (for existing engine code)
    # --------------------------------------------------------

    def get_full_context(self, max_exchanges: int = 2) -> str:
        """
        Returns a formatted string with recent conversation history.
        Compatibility with the old ConversationMemory API.
        """
        if not self.short_term:
            return ""

        recent = self.short_term[-max_exchanges:]
        lines = ["[Recent conversation]"]
        for entry in recent:
            lines.append(entry.content)
        return "\n".join(lines)

    def clear(self) -> None:
        """Reset memory for a new conversation."""
        self.short_term.clear()
        self.long_term.clear()
        self.episodic.clear()
        self._last_user_msg = None
        self._save()

    def get_context(self, max_exchanges: int = 3) -> str:
        """Compatibility: return formatted recent exchanges."""
        return self.get_full_context(max_exchanges=max_exchanges)

    def __len__(self) -> int:
        return len(self.short_term)

    def __bool__(self) -> bool:
        return len(self.short_term) > 0

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"short_term={len(self.short_term)}, "
            f"long_term={len(self.long_term)}, "
            f"episodic={len(self.episodic)})"
        )