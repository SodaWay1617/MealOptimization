import re
from collections import Counter

from app.shopping.aggregate import ingredient_spelling

def _words(name: str) -> set[str]:
    return set(re.findall(r"\w+", ingredient_spelling(name).casefold()))


def search_ingredients(recipes: list[dict], queries: list[str]) -> dict:
    catalog = Counter(
        (ingredient_spelling(item["name"]), item["unit"])
        for recipe in recipes if recipe["isSynced"]
        for item in recipe["ingredients"] if item["name"].strip()
    )
    entries = [(name, unit, count, _words(name)) for (name, unit), count in catalog.items()]
    results = {}
    for query in queries:
        words = _words(query)
        prefixes = {word[:4] for word in words if len(word) >= 4}
        matches = []
        for name, unit, count, candidate in entries:
            exact = len(words & candidate)
            shared = len(prefixes & {word[:4] for word in candidate if len(word) >= 4})
            if exact or shared:
                matches.append((words == candidate, exact, shared, count, name, unit))
        results[query] = [
            {"name": name, "unit": unit, "uses": count}
            for _, _, _, count, name, unit in sorted(matches, reverse=True)[:5]
        ]
    return results
