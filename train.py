import os
import json
import yaml
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer
from chatterbot.trainers import ChatterBotCorpusTrainer
from assets.init import get_logic_adapters
from core.utils import resource_path

def train_bot():
    print("--- Initializing NEUTRON Training Sequence ---")

    CONFIG_FILE_PATH = resource_path('config.json')
    
    with open(CONFIG_FILE_PATH, 'r') as f:
        config_data = json.load(f)
    DB_PATH = resource_path(config_data.get("db_path", "database/database.db"))
    
    # Ensure the database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Initialize Bot with current DB settings
    bot = ChatBot(
        'NEUTRON',
        storage_adapter='chatterbot.storage.SQLStorageAdapter',
        database_uri=f'sqlite:///{DB_PATH}'.replace('\\', '/'),
        logic_adapters=get_logic_adapters()
    )
    
    # Initialize trainers
    list_trainer = ListTrainer(bot)
    corpus_trainer = ChatterBotCorpusTrainer(bot)

    # 1. Train from ChatterBot's English Corpus
    print("Ingesting ChatterBot English Corpus...")
    corpus_trainer.train("chatterbot.corpus.english")

    # 1. Train from cleaned_chat.txt
    if os.path.exists('cleaned_chat.txt'):
        print("Loading WhatsApp training data...")
        with open('cleaned_chat.txt', 'r', encoding='utf-8') as f:
            conversation = [line.strip() for line in f.readlines() if line.strip()]
        
        if conversation:
            print(f"Ingesting {len(conversation)} conversation turns from cleaned_chat.txt...")
            list_trainer.train(conversation)
        else:
            print("cleaned_chat.txt is empty or contains no valid conversation turns.")
    
    # 2. Train from Pidgin Training Data
    from assets.pidgin_preprocessing import PIDGIN_TRAINING_DATA
    print("Ingesting Pidgin language mappings...")
    for pair in PIDGIN_TRAINING_DATA:
        list_trainer.train(pair)

    # 3. Train from custom YAML conversation files
    data_dir = resource_path('data')
    yml_files = [f for f in os.listdir(data_dir) if f.endswith('.yml')]

    for yml_file in yml_files:
        file_path = os.path.join(data_dir, yml_file)
        print(f"Ingesting conversations from {yml_file}...")
        # ChatterBot's YAML training expects a path relative to its corpus directory
        # or a direct list of conversations. Since these are custom, ListTrainer is appropriate.
        try:
            # Load YAML content and train
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                if 'conversations' in data:
                    for conversation_list in data['conversations']:
                        if isinstance(conversation_list, list) and len(conversation_list) > 1:
                            list_trainer.train(conversation_list)
                        else:
                            print(f"Skipping malformed conversation in {yml_file}: {conversation_list}")
                else:
                    print(f"No 'conversations' key found in {yml_file}")
        except Exception as e:
            print(f"Error training from {yml_file}: {e}")

    print("--- Training Complete. Database Updated. ---")

if __name__ == "__main__":
    train_bot()