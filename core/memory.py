"""
Contextual Memory Module — Stores recent conversation exchanges and maintains
a short-term "working memory" so the assistant can refer back to earlier topics.

Architecture:
- A JSON file (`data/conversation_memory.json`) stores recent exchanges per session.
- A rolling window keeps the last N exchanges (default: 10).
- A summary of the conversation so far is generated periodically to provide
  compact context.
- The memory is loaded on engine init and updated after every response.
- Disk writes are debounced to avoid I/O overhead on rapid exchanges.
"""

from __future__ import annotations

import json
import logging
import os
from collections import deque
from datetime import datetime
from typing import Any, Deque, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


# ─── Constants ───────────────────────────────────────────────────────────────
DEFAULT_MEMORY_FILE: str = os.path.join("data", "conversation_memory.json")
"""Default path for the memory persistence file."""

MAX_EXCHANGES: int = 10
"""Maximum number of exchanges kept in the rolling window."""

MAX_SUMMARY_LENGTH: int = 300
"""Maximum character length of the generated conversation summary."""

SAVE_DEBOUNCE_MS: int = 2000
"""Milliseconds to wait before writing to disk after the last change."""


# ─── Topic Keyword Registry ──────────────────────────────────────────────────
# A declarative mapping of keyword tuples -> topic descriptions for _extract_topic.
# Ordered from most specific to least specific.
_TOPIC_RULES: List[Tuple[Tuple[str, ...], str]] = [
    (("cpu", "usage", "load", "processor"), "asked about CPU usage"),
    (("memory", "ram"), "asked about memory"),
    (("battery",), "asked about battery"),
    (("disk", "storage", "space"), "asked about disk space"),
    (("uptime",), "asked about system uptime"),
    (("my ip",), "asked about IP address"),
    (("weather", "temperature", "forecast"), "asked about weather"),
    (("time",), "asked the time"),
    (("date",), "asked the date"),
    (("wikipedia", "who is"), "asked about {query}"),
    (("what is",), "asked about {query}"),
    (("youtube",), "wanted to play or search {query}"),
    (("play",), "wanted to play or search {query}"),
    (("search", "google"), "searched for {query}"),
    (("create", "make", "type"), "wanted to create something"),
    (("delete", "remove"), "wanted to delete something"),
    (("shutdown",), "wanted to shut down"),
    (("restart",), "wanted to restart"),
    (("lock",), "wanted to lock the PC"),
    (("screenshot",), "took a screenshot"),
]


class ConversationMemory:
    """Manages contextual memory across chat sessions.

    Stores:
      - session_id: a timestamp-based session identifier (reset on app launch)
      - exchanges: a deque of {role, text, timestamp} dicts (rolling window)
      - summary: a brief text summary of the conversation so far

    Args:
        memory_file: Path to the JSON persistence file.
            Defaults to ``DEFAULT_MEMORY_FILE``.
        max_exchanges: Maximum number of exchanges to retain.
            Defaults to ``MAX_EXCHANGES``.
    """

    def __init__(
        self,
        memory_file: Optional[str] = None,
        max_exchanges: int = MAX_EXCHANGES,
    ) -> None:
        self.memory_file: str = memory_file or DEFAULT_MEMORY_FILE
        self.max_exchanges: int = max_exchanges
        self.exchanges: Deque[Dict[str, str]] = deque(maxlen=max_exchanges)
        self.summary: str = ""
        self.session_id: str = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Debounce timer handle for delayed disk writes
        self._save_timer_id: Optional[str] = None

        self._load()

    # ──────────────────────────────────────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────────────────────────────────────

    def add_exchange(self, role: str, text: str) -> None:
        """Record a user or assistant message.

        Args:
            role: ``"user"`` or ``"assistant"``.
            text: The message content.

        Raises:
            ValueError: If *role* is not ``"user"`` or ``"assistant"``.
        """
        role = role.strip().lower()
        if role not in ("user", "assistant"):
            raise ValueError(
                f"Invalid role: '{role}'. Must be 'user' or 'assistant'."
            )

        text = text.strip()
        if not text:
            logger.debug("Ignoring empty exchange for role '%s'", role)
            return

        entry: Dict[str, str] = {
            "role": role,
            "text": text,
            "timestamp": datetime.now().isoformat(),
        }
        self.exchanges.append(entry)
        self._update_summary(text, role)
        self._schedule_save()

    def get_context(self, max_exchanges: int = 3) -> str:
        """Return a human-readable context string of the last N exchanges.

        Args:
            max_exchanges: How many recent exchanges to include (default 3).

        Returns:
            A formatted string like::

                [Recent conversation]
                User: hello
                Assistant: hi there
                User: what's my cpu usage?
                Assistant: Your CPU is at 23%
        """
        if not self.exchanges:
            return ""

        recent: List[Dict[str, str]] = list(self.exchanges)[-max_exchanges:]
        lines: List[str] = ["[Recent conversation]"]
        for entry in recent:
            role_label = "User" if entry["role"] == "user" else "Assistant"
            lines.append(f"{role_label}: {entry['text']}")
        return "\n".join(lines)

    def get_summary(self) -> str:
        """Return the conversation summary (compact one-liner)."""
        return self.summary

    def get_full_context(self, max_exchanges: int = 3) -> str:
        """Return both summary and recent exchanges for maximum context.

        Args:
            max_exchanges: How many recent exchanges to include (default 3).

        Returns:
            A combined string with the summary followed by the recent
            conversation history, separated by a blank line.
        """
        parts: List[str] = []
        if self.summary:
            parts.append(f"[Conversation so far] {self.summary}")
        context = self.get_context(max_exchanges)
        if context:
            parts.append(context)
        return "\n\n".join(parts)

    def clear(self) -> None:
        """Reset memory for a new conversation."""
        self.exchanges.clear()
        self.summary = ""
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._cancel_save()
        self._save_now()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize memory to a dictionary for JSON persistence.

        Returns:
            A dictionary with keys ``session_id``, ``summary``, and
            ``exchanges``.
        """
        return {
            "session_id": self.session_id,
            "summary": self.summary,
            "exchanges": list(self.exchanges),
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Magic methods
    # ──────────────────────────────────────────────────────────────────────────

    def __len__(self) -> int:
        """Return the number of stored exchanges."""
        return len(self.exchanges)

    def __bool__(self) -> bool:
        """Return ``True`` if there is at least one exchange stored."""
        return len(self.exchanges) > 0

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"session_id={self.session_id!r}, "
            f"exchanges={len(self.exchanges)}, "
            f"summary={self.summary!r})"
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────────────────────────────────────

    def _update_summary(self, text: str, role: str) -> None:
        """Append a short phrase about this exchange to the ongoing summary.

        Uses a simple heuristic: extract the key topic from the user's message
        and append it to the ongoing summary, trimming if necessary.

        Assistant messages are not summarized to avoid repetitive noise.
        """
        if role != "user":
            return

        topic = self._extract_topic(text)
        if not topic:
            return

        if self.summary:
            self.summary += f"; {topic}"
        else:
            self.summary = topic

        # Trim summary if it exceeds the limit, keeping the most recent part
        if len(self.summary) > MAX_SUMMARY_LENGTH:
            # Keep the last MAX_SUMMARY_LENGTH characters, prefixed with "..."
            self.summary = "..." + self.summary[-(MAX_SUMMARY_LENGTH - 3):]

    def _extract_topic(self, text: str) -> str:
        """Extract a short topic phrase from input text.

        Uses a declarative keyword registry (``_TOPIC_RULES``) for
        maintainable matching. Falls back to capturing the first few words.

        Examples:
            ``"what is my cpu usage?"`` -> ``"asked about CPU usage"``
            ``"lock my pc"`` -> ``"wanted to lock the PC"``
            ``"weather in London"`` -> ``"asked about weather"``

        Args:
            text: The raw user or assistant message text.

        Returns:
            A short descriptive string, or an empty string if no topic could
            be determined.
        """
        text_lower = text.lower().strip()
        if not text_lower:
            return ""

        # Check declarative keyword rules (ordered by specificity)
        for keywords, description in _TOPIC_RULES:
            if any(kw in text_lower for kw in keywords):
                if "{query}" in description:
                    # Substitute a truncated version of the user's text
                    truncated = text[:60]
                    return description.format(query=truncated)
                return description

        # Generic fallback: grab first ~5 words
        words = text.split()[:6]
        if words:
            snippet = " ".join(words)
            ellipsis = "..." if len(text.split()) > 6 else ""
            return f'said: "{snippet}{ellipsis}"'

        return ""

    def _cancel_save(self) -> None:
        """Cancel a previously scheduled debounced save, if any."""
        if self._save_timer_id is not None:
            try:
                from tkinter import _default_root

                if _default_root is not None:
                    _default_root.after_cancel(self._save_timer_id)
            except (ImportError, RuntimeError, Exception):
                pass
            self._save_timer_id = None

    def _schedule_save(self) -> None:
        """Debounce disk writes: save after ``SAVE_DEBOUNCE_MS`` of inactivity."""
        self._cancel_save()

        # Try to use the tkinter mainloop timer for debouncing
        try:
            from tkinter import _default_root

            if _default_root is not None:
                self._save_timer_id = _default_root.after(
                    SAVE_DEBOUNCE_MS, self._save
                )
                return
        except (ImportError, RuntimeError, Exception):
            pass

        # Fallback: save immediately when no tkinter root is available
        self._save()

    def _save(self) -> None:
        """Persist memory to JSON file (debounced callback target)."""
        self._save_timer_id = None
        self._save_now()

    def _save_now(self) -> None:
        """Immediately persist memory to JSON file."""
        try:
            dir_path = os.path.dirname(self.memory_file)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
        except OSError as exc:
            logger.warning(
                "Failed to save memory to %s: %s", self.memory_file, exc
            )
        except Exception as exc:
            logger.error("Unexpected error saving memory: %s", exc)

    def _load(self) -> None:
        """Restore memory from JSON file, if it exists.

        If the file is missing or corrupt, the session starts fresh.
        """
        if not os.path.exists(self.memory_file):
            logger.debug("No memory file found at %s; starting fresh.", self.memory_file)
            return

        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                data: Dict[str, Any] = json.load(f)

            self.session_id = data.get("session_id", self.session_id)
            self.summary = data.get("summary", "")
            self.exchanges.clear()
            for entry in data.get("exchanges", []):
                if isinstance(entry, dict) and "role" in entry and "text" in entry:
                    self.exchanges.append(entry)
                else:
                    logger.debug("Skipping malformed memory entry: %s", entry)

            logger.debug(
                "Loaded memory: %d exchanges, session %s",
                len(self.exchanges),
                self.session_id,
            )
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning(
                "Could not load memory from %s (starting fresh): %s",
                self.memory_file,
                exc,
            )
        except Exception as exc:
            logger.error("Unexpected error loading memory: %s", exc)