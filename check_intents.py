import json
from pathlib import Path

file_path = Path("dataset/intents.json")

with open(file_path, "r", encoding="utf-8") as file:
    intents = json.load(file)

print("Total intents:", len(intents))
print("\nFirst intent structure:\n")
print(json.dumps(intents[0], indent=4))