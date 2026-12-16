
from types import SimpleNamespace

from app.services.ai_matching import (
    calculate_ai_match,
    get_match_label,
    get_match_details
)

missing_child = SimpleNamespace(
    description="A boy wearing a blue shirt and black trousers",
    age=10,
    gender="Male",
    last_seen_location="Pune Maharashtra"
)

found_child = SimpleNamespace(
    description="A young boy with blue clothes and black pants",
    age=10,
    gender="Male",
    last_seen_location="Pune Maharashtra"
)

score = calculate_ai_match(missing_child, found_child)

print("AI Similarity Score:", score)
print("Match Category:", get_match_label(score))

print("\nDetailed AI Analysis:")
print(get_match_details(missing_child, found_child))
