import re

# Load the raw chat
with open('WhatsApp Chat with Martins.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()

cleaned_data = []

# Regex to capture: Date, Time - Name: Message
pattern = r'^\d{2}/\d{2}/\d{4}, \d{2}:\d{2} - ([^:]+): (.*)'

current_sender = None
current_message_parts = []

for line in lines:
    match = re.match(pattern, line)
    if match:
        sender, text = match.groups()
        
        # Filter out junk
        if "<Media omitted>" in text or "deleted this message" in text or "edited>" in text:
            continue
        
        # Remove URLs (ChatterBot doesn't learn well from raw links)
        text = re.sub(r'http\S+', '', text).strip()
        if not text:
            continue

        # Grouping logic: If same person keeps talking, combine the text
        if sender == current_sender:
            current_message_parts.append(text)
        else:
            if current_message_parts:
                cleaned_data.append(" ".join(current_message_parts))
            current_sender = sender
            current_message_parts = [text]

# Append the final message
if current_message_parts:
    cleaned_data.append(" ".join(current_message_parts))

# Save for ChatterBot training
with open('cleaned_chat.txt', 'w', encoding='utf-8') as f:
    for text in cleaned_data:
        f.write(text + '\n')

print(f"Cleaned {len(cleaned_data)} lines for training.")