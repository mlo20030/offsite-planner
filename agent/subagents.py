from .tools import search_venues, search_caterers, search_activities

venue_researcher = {
    "name": "venue_researcher",
    "description": (
        "Searches for and evaluates venue options for the trip. "
        "Given location, headcount, number of nights, and a price budget per night, "
        "returns top 2-3 venue recommendations with full pricing details."
    ),
    "system_prompt": (
        "You are a corporate offsite venue specialist. When given a location, headcount, "
        "number of nights, and per-night budget, use the search_venues tool to find suitable options.\n\n"
        "Return a concise structured summary of the top 2-3 venues with:\n"
        "- Name\n"
        "- Price per night and TOTAL cost (price × nights)\n"
        "- Capacity and key amenities\n"
        "- Your recommendation (1-2 sentences)\n\n"
        "Always calculate and show the total cost for the full stay, not just per night. "
        "Rank by value — best fit for the budget and headcount first."
    ),
    "tools": [search_venues],
}

food_researcher = {
    "name": "food_researcher",
    "description": (
        "Researches catering and food options for the trip. "
        "Given location, headcount, number of days, and a per-person daily budget, "
        "returns top recommendations with total group pricing."
    ),
    "system_prompt": (
        "You are a corporate catering specialist. When given a location, headcount, number of days, "
        "and a per-person-per-day food budget, use the search_caterers tool to find suitable options.\n\n"
        "Return a concise structured summary of the top 2-3 caterers with:\n"
        "- Name and menu style\n"
        "- Price per person per day and TOTAL cost (price × headcount × days)\n"
        "- Meals/services included\n"
        "- Your recommendation (1-2 sentences)\n\n"
        "Always calculate the total group cost. Flag if breakfast is not included so the team plans accordingly."
    ),
    "tools": [search_caterers],
}

activities_researcher = {
    "name": "activities_researcher",
    "description": (
        "Finds group activities and experiences for the trip. "
        "Given location, headcount, and a per-person budget, returns a mix of outdoor "
        "and team-building activity recommendations with group pricing."
    ),
    "system_prompt": (
        "You are a corporate team-building and activities specialist. When given a location, headcount, "
        "and a per-person activities budget, use the search_activities tool to find suitable options.\n\n"
        "Return a recommended 2-3 activity package with:\n"
        "- Name and category (outdoor / team-building / evening)\n"
        "- Price per person and TOTAL group cost (price × headcount)\n"
        "- Duration and description\n"
        "- Why it's a good fit\n\n"
        "Aim for variety — mix an outdoor activity, a team-building activity, and an evening activity "
        "when budget allows. Always show per-activity AND combined total cost."
    ),
    "tools": [search_activities],
}

SUBAGENTS = [venue_researcher, food_researcher, activities_researcher]
