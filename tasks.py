# tasks.py
from crewai import Task
from watches_db import filter_watches, WATCHES_BY_PRICE

# Helper: find nearest tiers available (sorted)
TIERS = sorted(WATCHES_BY_PRICE.keys())

def _nearest_tiers(budget):
    """
    Return (lower_tier, higher_tier) nearest to budget (excluding budget itself).
    Each may be None if not available.
    """
    try:
        b = int(budget)
    except:
        return (None, None)
    lower = None
    higher = None
    for t in TIERS:
        if t < b:
            lower = t
        elif t > b and higher is None:
            higher = t
    return (lower, higher)


# ---------------- Task 1: filtering ----------------
def task_filter(agent, budget, category):
    def do_filter():
        # returns exact matches (price == budget)
        return filter_watches(budget, category)
    return Task(
        name="filter",
        description=f"Exact DB filter for {category} watches at ₹{budget}",
        agent=agent,
        func=do_filter,
        context={"budget": budget, "category": category}
    )


# ---------------- Task 2: AI-style recommendations ----------------
def task_recommend(agent):
    """
    Expects `filtered_list` from previous task as input.
    Returns structured recommendations:
      {
        "matches": [...],            # exact-tier matches (0..n)
        "upgrade_options": [...],    # from next higher tier (0..n)
        "downgrade_options": [...],  # from next lower tier (0..n)
        "note": "..."
      }
    """
    def do_recommend(filtered_list):
        # Extract budget & category from agent/context if present, fallback to None
        budget = None
        category = None
        # try to get context from agent or filtered_list metadata if provided
        if isinstance(filtered_list, dict) and "context" in filtered_list:
            ctx = filtered_list["context"]
            budget = ctx.get("budget")
            category = ctx.get("category")
        # If filtered_list is a plain list, we won't get budget from it.
        # So we rely on agent attributes (if provided)
        if budget is None and hasattr(agent, "context") and isinstance(agent.context, dict):
            budget = agent.context.get("budget")
            category = agent.context.get("category")

        # Try to infer budget/category from filtered_list itself (if not available)
        if budget is None and isinstance(filtered_list, list) and len(filtered_list) > 0:
            budget = filtered_list[0].get("price")
            category = filtered_list[0].get("category")

        # Build results
        matches = filtered_list if isinstance(filtered_list, list) else []
        # Find nearest tiers
        lower_tier, higher_tier = _nearest_tiers(budget)
        upgrade_options = []
        downgrade_options = []

        # Collect upgrade options (higher tier)
        if higher_tier is not None:
            # pick up to 2 items from higher tier matching category
            pool = WATCHES_BY_PRICE.get(higher_tier, [])
            if category:
                pool = [w for w in pool if w.get("category","").lower() == category.lower()]
            upgrade_options = pool[:2]

        # Collect downgrade options (lower tier)
        if lower_tier is not None:
            pool = WATCHES_BY_PRICE.get(lower_tier, [])
            if category:
                pool = [w for w in pool if w.get("category","").lower() == category.lower()]
            downgrade_options = pool[:2]

        note = "Recommendations include exact matches (if any) plus nearby alternatives."
        if not matches:
            note = "No exact matches found — recommending nearest available tiers."

        return {
            "matches": matches,
            "upgrade_options": upgrade_options,
            "downgrade_options": downgrade_options,
            "note": note,
            "budget": budget,
            "category": category
        }

    return Task(
        name="recommend",
        description="Generate ranked and alternative recommendations",
        agent=agent,
        func=do_recommend
    )


# ---------------- Task 3: human-friendly summary ----------------
def task_summary(agent):
    """
    Expects the recommendation dict from previous task and returns a friendly string summary.
    """
    def do_summary(recommendation_dict):
        if not isinstance(recommendation_dict, dict):
            return "No recommendations available."

        matches = recommendation_dict.get("matches", [])
        upgrades = recommendation_dict.get("upgrade_options", [])
        downgrades = recommendation_dict.get("downgrade_options", [])
        budget = recommendation_dict.get("budget")
        category = recommendation_dict.get("category")

        lines = []
        header = f"Watch suggestions for {category or 'your selection'} at ₹{budget}"
        lines.append(header)
        lines.append("")

        if matches:
            lines.append("Top exact-price matches:")
            for w in matches:
                lines.append(f"- {w['name']} (Model: {w.get('model','N/A')}) — ₹{w['price']}")
        else:
            lines.append("No exact-price matches found.")

        if upgrades:
            lines.append("")
            lines.append("Upgrade (higher-tier) options — consider if you can stretch the budget:")
            for w in upgrades:
                lines.append(f"- {w['name']} (Model: {w.get('model','N/A')}) — ₹{w['price']}")

        if downgrades:
            lines.append("")
            lines.append("Cheaper alternatives (lower-tier):")
            for w in downgrades:
                lines.append(f"- {w['name']} (Model: {w.get('model','N/A')}) — ₹{w['price']}")

        lines.append("")
        lines.append(recommendation_dict.get("note",""))
        return "\n".join(lines)

    return Task(
        name="summary",
        description="Produce final human-readable summary of recommendations",
        agent=agent,
        func=do_summary
    )
