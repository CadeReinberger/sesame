import json
import math
import qbreader
from qbreader.synchronous import Sync

PAGE_SIZE = 100

def tossup_to_dict(t):
    return {
        "question": t.question,
        "question_sanitized": t.question_sanitized,
        "answer": t.answer,
        "answer_sanitized": t.answer_sanitized,
        "category": str(t.category),
        "subcategory": str(t.subcategory),
        "difficulty": str(t.difficulty),
        "set": t.set.name,
        "packet": t.packet.number,
        "number": t.number,
    }

def bonus_to_dict(b):
    return {
        "leadin": b.leadin,
        "leadin_sanitized": b.leadin_sanitized,
        "parts": list(b.parts),
        "parts_sanitized": list(b.parts_sanitized),
        "answers": list(b.answers),
        "answers_sanitized": list(b.answers_sanitized),
        "values": list(b.values) if b.values is not None else None,
        "difficulty_modifiers": [str(m) for m in b.difficultyModifiers] if b.difficultyModifiers is not None else None,
        "category": str(b.category),
        "subcategory": str(b.subcategory),
        "difficulty": str(b.difficulty),
        "set": b.set.name,
        "packet": b.packet.number,
        "number": b.number,
    }

def fetch_all_tossups(client, set_name):
    tossups = []
    page = 1
    total = None
    while True:
        resp = client.query(
            questionType="tossup",
            setName=set_name,
            categories="Literature",
            maxReturnLength=PAGE_SIZE,
            tossupPagination=page,
        )
        tossups.extend(resp.tossups)
        if total is None:
            total = resp.tossups_found
        fetched = len(tossups)
        print(f"  tossups: {fetched}/{total}")
        if fetched >= total or len(resp.tossups) == 0:
            break
        page += 1
    return [tossup_to_dict(t) for t in tossups]

def fetch_all_bonuses(client, set_name):
    bonuses = []
    page = 1
    total = None
    while True:
        resp = client.query(
            questionType="bonus",
            setName=set_name,
            categories="Literature",
            maxReturnLength=PAGE_SIZE,
            bonusPagination=page,
        )
        bonuses.extend(resp.bonuses)
        if total is None:
            total = resp.bonuses_found
        fetched = len(bonuses)
        print(f"  bonuses: {fetched}/{total}")
        if fetched >= total or len(resp.bonuses) == 0:
            break
        page += 1
    return [bonus_to_dict(b) for b in bonuses]

def main():
    with open("use_sets.txt") as f:
        set_names = [line.strip() for line in f if line.strip()]

    client = Sync()
    result = {}

    for set_name in set_names:
        print(f"\nFetching: {set_name}")
        tossups = fetch_all_tossups(client, set_name)
        bonuses = fetch_all_bonuses(client, set_name)
        result[set_name] = {"tossups": tossups, "bonuses": bonuses}
        print(f"  -> {len(tossups)} tossups, {len(bonuses)} bonuses")

    with open("used_questions.json", "w") as f:
        json.dump(result, f, indent=2)

    print("\nSaved to used_questions.json")

if __name__ == "__main__":
    main()
