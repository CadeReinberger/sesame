import json

with open("used_questions.json") as f:
    data = json.load(f)

for set_name, questions in data.items():
    n_tossups = len(questions["tossups"])
    n_bonuses = len(questions["bonuses"])
    print(f"{set_name}: {n_tossups} tossups, {n_bonuses} bonuses")
