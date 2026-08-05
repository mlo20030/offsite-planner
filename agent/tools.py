import json
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv(Path(__file__).parent.parent / ".env", override=True)

DATA_DIR = Path(__file__).parent.parent / "data"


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
            local = [v for v in venues if location.lower() in v["location"].lower()]
            hint = (
                f" The largest capacity any venue in {location} offers is "
                f"{max(v['capacity'] for v in local)}."
                if local
                else f" No venues are listed in {location} at all."
            )
            return (
                f"NO_MATCH: no venue in {location} can hold a group of {min_capacity}.{hint}"
                " Do not retry this search with a different capacity, and do not invent a venue"
                " line item. Report this limitation to the user instead."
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
            local = [c for c in caterers if location.lower() in c["location"].lower()]
            hint = (
                f" Caterers in {location} serve groups of"
                f" {min(c['min_headcount'] for c in local)} to"
                f" {max(c['max_headcount'] for c in local)} people."
                if local
                else f" No caterers are listed in {location} at all."
            )
            return (
                f"NO_MATCH: no caterer in {location} serves a group of {headcount}.{hint}"
                " Do not retry this search with a different headcount, and do not invent a food"
                " line item (including a $0 or 'self-catered' one). Report this limitation to the"
                " user instead."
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
            local = [a for a in activities if location.lower() in a["location"].lower()]
            hint = (
                f" Activities in {location} take groups of"
                f" {min(a['min_group'] for a in local)} to"
                f" {max(a['max_group'] for a in local)} people."
                if local
                else f" No activities are listed in {location} at all."
            )
            return (
                f"NO_MATCH: no activity in {location} fits a group of {headcount}.{hint}"
                " Do not retry this search with a different headcount, and do not invent an"
                " activity line item (including a $0 or 'self-arranged' one). Report this"
                " limitation to the user instead."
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
