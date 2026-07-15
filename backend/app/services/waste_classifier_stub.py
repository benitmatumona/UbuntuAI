"""
Rule-based keyword lookup — Day 1-2 stand-in for the real YOLOv11 Computer
Vision Agent (Phase 1/4). Same return shape (a category string), so the
router/service calling this doesn't change when it's swapped out.

Phase 7: categories aligned to PETCO's actual South African recycling
taxonomy (https://petco.co.za) instead of a generic "recyclable" bucket —
PETCO specifically tracks PET plastic separately from other recyclables,
and SA municipal recycling streams commonly separate HDPE, glass, paper,
and metal too. A generic "recyclable" was accurate but not useful for
telling someone which bin or drop-off point to use.
"""

# category -> (keywords, disposal guidance)
TAXONOMY = {
    "pet_plastic": (
        ["bottle", "cooldrink", "soda bottle", "water bottle", "pet"],
        "PET plastic — rinse and place in your recycling bin, or drop off at a PETCO collection point.",
    ),
    "hdpe_plastic": (
        ["milk bottle", "shampoo bottle", "detergent bottle", "hdpe", "bottle cap", "lid"],
        "HDPE plastic — recyclable, but check locally as not all municipal collections accept bottle caps loose.",
    ),
    "glass": (
        ["glass", "jar", "wine bottle", "beer bottle"],
        "Glass — recyclable indefinitely. Separate by colour if your local depot requires it.",
    ),
    "paper_cardboard": (
        ["paper", "cardboard", "newspaper", "box", "carton"],
        "Paper/cardboard — keep dry and flatten boxes before recycling.",
    ),
    "metal": (
        ["can", "tin", "aluminium", "aluminum", "metal"],
        "Metal — rinse cans and recycle; most municipal collections accept these loose.",
    ),
    "organic": (
        ["food", "banana", "leftover", "peel", "vegetable", "fruit", "compost"],
        "Organic waste — compost if possible, otherwise general waste (not recyclable via PETCO streams).",
    ),
}


def classify_waste(item: str) -> str:
    if not item:
        return "unknown"

    item = item.lower()
    for category, (keywords, _guidance) in TAXONOMY.items():
        if any(kw in item for kw in keywords):
            return category

    return "general"


def disposal_guidance(category: str) -> str:
    """Human-readable disposal instructions for a classified category —
    used to make the waste recommendation actionable, not just labeled."""
    for cat, (_keywords, guidance) in TAXONOMY.items():
        if cat == category:
            return guidance
    if category == "general":
        return "General waste — not currently recyclable via standard municipal streams."
    return "Unable to determine disposal guidance for this item."
