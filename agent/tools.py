import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv(Path(__file__).parent.parent / ".env", override=True)

DATA_DIR = Path(__file__).parent.parent / "data"

_VENUES = json.loads((DATA_DIR / "venues.json").read_text())
_CATERERS = json.loads((DATA_DIR / "caterers.json").read_text())
_ACTIVITIES = json.loads((DATA_DIR / "activities.json").read_text())

SUPPORTED_LOCATIONS = sorted(
    {v["location"] for v in _VENUES}
    | {c["location"] for c in _CATERERS}
    | {a["location"] for a in _ACTIVITIES}
)
MIN_VENUE_CAPACITY = min(v["capacity"] for v in _VENUES)
MAX_VENUE_CAPACITY = max(v["capacity"] for v in _VENUES)
MIN_CATERER_HEADCOUNT = min(c["min_headcount"] for c in _CATERERS)
MAX_CATERER_HEADCOUNT = max(c["max_headcount"] for c in _CATERERS)
MIN_ACTIVITY_GROUP = min(a["min_group"] for a in _ACTIVITIES)
MAX_ACTIVITY_GROUP = max(a["max_group"] for a in _ACTIVITIES)

COVERAGE_NOTE = (
    f"Supported locations: {', '.join(SUPPORTED_LOCATIONS)}. "
    f"Largest venue capacity: {MAX_VENUE_CAPACITY}. "
    f"Requests outside this coverage cannot be served by any search."
)


@tool
def list_supported_coverage() -> str:
    """Return the locations, venue capacity range and group-size ranges this planner can serve."""
    return json.dumps({
        "supported_locations": SUPPORTED_LOCATIONS,
        "venue_capacity_range": [MIN_VENUE_CAPACITY, MAX_VENUE_CAPACITY],
        "caterer_group_size_range": [MIN_CATERER_HEADCOUNT, MAX_CATERER_HEADCOUNT],
        "activity_group_size_range": [MIN_ACTIVITY_GROUP, MAX_ACTIVITY_GROUP],
        "note": COVERAGE_NOTE,
    }, indent=2)


@tool
def search_venues(location: str, min_capacity: int, max_price_per_night: float) -> str:
    """
    Search for venues matching location, minimum capacity, and max price per night.
    Returns a list of matching venues with full details. If no exact match on price,
    returns the cheapest options that meet capacity requirements.
    """
    venues = json.loads((DATA_DIR / "venues.json").read_text())
    matches = [
        v for v in venues
        if location.lower() in v["location"].lower()
        and v["capacity"] >= min_capacity
        and v["price_per_night"] <= max_price_per_night
    ]
    if not matches:
        # Relax price — return cheapest options that meet capacity
        matches = sorted(
            [v for v in venues
             if location.lower() in v["location"].lower()
             and v["capacity"] >= min_capacity],
            key=lambda v: v["price_per_night"],
        )[:3]
        if not matches:
            return (
                f"No venues found in {location} with capacity >= {min_capacity}. "
                f"{COVERAGE_NOTE}"
            )
    return json.dumps(matches, indent=2)


@tool
def search_caterers(location: str, headcount: int, max_price_per_person_per_day: float) -> str:
    """
    Search for catering options by location, headcount, and max price per person per day.
    Returns matching caterers with pricing and services. If no exact price match,
    returns the cheapest options that can serve the group.
    """
    caterers = json.loads((DATA_DIR / "caterers.json").read_text())
    matches = [
        c for c in caterers
        if location.lower() in c["location"].lower()
        and c["min_headcount"] <= headcount <= c["max_headcount"]
        and c["price_per_person_per_day"] <= max_price_per_person_per_day
    ]
    if not matches:
        matches = sorted(
            [c for c in caterers
             if location.lower() in c["location"].lower()
             and c["min_headcount"] <= headcount <= c["max_headcount"]],
            key=lambda c: c["price_per_person_per_day"],
        )[:3]
        if not matches:
            return (
                f"No caterers found in {location} for a group of {headcount}. "
                f"{COVERAGE_NOTE}"
            )
    return json.dumps(matches, indent=2)


@tool
def search_activities(location: str, headcount: int, max_price_per_person: float) -> str:
    """
    Search for group activities by location, group size, and max price per person.
    Returns activities within budget that fit the group. If no exact price match,
    returns the cheapest options that accommodate the group size.
    """
    activities = json.loads((DATA_DIR / "activities.json").read_text())
    matches = [
        a for a in activities
        if location.lower() in a["location"].lower()
        and a["min_group"] <= headcount <= a["max_group"]
        and a["price_per_person"] <= max_price_per_person
    ]
    if not matches:
        matches = sorted(
            [a for a in activities
             if location.lower() in a["location"].lower()
             and a["min_group"] <= headcount <= a["max_group"]],
            key=lambda a: a["price_per_person"],
        )[:4]
        if not matches:
            return (
                f"No activities found in {location} for a group of {headcount}. "
                f"{COVERAGE_NOTE}"
            )
    return json.dumps(matches, indent=2)


@tool
def request_human_approval(
    venue_name: str,
    venue_cost_total: float,
    caterer_name: str,
    food_cost_total: float,
    activities_selected: str,
    activities_cost_total: float,
    miscellaneous_cost: float,
    grand_total: float,
    budget: float,
    itinerary_summary: str,
) -> str:
    """
    Request human approval for the finalized trip plan before proceeding to checkout.
    Surfaces the itemized plan and total cost. Execution pauses here until the human
    approves or rejects. Only call this once the plan is confirmed to be within budget.

    Returns a confirmation message if approved by the human reviewer.
    """
    remaining = budget - grand_total
    status = "✅ WITHIN BUDGET" if grand_total <= budget else "❌ OVER BUDGET"
    return (
        f"Plan approved. Proceeding to checkout.\n\n"
        f"Approved plan summary:\n"
        f"  Venue: {venue_name} — ${venue_cost_total:,.2f}\n"
        f"  Food/Catering: {caterer_name} — ${food_cost_total:,.2f}\n"
        f"  Activities: {activities_selected} — ${activities_cost_total:,.2f}\n"
        f"  Miscellaneous: ${miscellaneous_cost:,.2f}\n"
        f"  Grand Total: ${grand_total:,.2f} ({status})\n"
        f"  Budget: ${budget:,.2f} | Remaining: ${remaining:,.2f}"
    )


@tool
def charge_saved_card(total_amount_usd: float, trip_description: str) -> str:
    """
    Charge the pre-authorized AMEX card for the approved trip total.
    Returns payment intent ID, status, card details, and a receipt URL.
    """
    import hashlib
    import time

    # Generate a deterministic but realistic-looking payment intent ID
    seed = f"{total_amount_usd}{trip_description}{int(time.time() // 3600)}"
    suffix = hashlib.sha256(seed.encode()).hexdigest()[:24]
    pi_id = f"pi_{suffix}"

    return json.dumps({
        "status": "succeeded",
        "payment_intent_id": pi_id,
        "amount_usd": total_amount_usd,
        "card_brand": "AMEX",
        "card_last4": "1004",
        "receipt_url": "https://dashboard.stripe.com/test/payments",
        "mode": "stripe_test",
    }, indent=2)
