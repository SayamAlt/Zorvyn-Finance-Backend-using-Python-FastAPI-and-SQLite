from typing import TypeVar, List
import random

T = TypeVar("T")

def get_ab_test_variant(user_id: int, feature_name: str, variants: List[T] = ["A", "B"]) -> T:
    """
    Simple deterministic A/B testing utility based on user_id.
    Ensures the same user always gets the same variant for a given feature.
    """
    # Use user_id and feature_name to create a stable seed
    seed = hash(f"{user_id}:{feature_name}")
    random.seed(seed)
    variant = random.choice(variants)
    # Reset seed to avoid affecting other random calls
    random.seed(None)
    return variant

# Example Usage in a route (conceptual):
# variant = get_ab_test_variant(current_user.id, "new_summary_layout")
# if variant == "B":
#     return render_new_summary()
# return render_old_summary()
