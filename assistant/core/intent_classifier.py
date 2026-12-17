import re
from typing import Any

from assistant.queries.data_loader import normalize_text

COUNTRY_ALIASES = {
    "egypt": "egypt",
    "china": "china",
    "india": "india",
    "united arab emirates": "united_arab_emirates",
    "uae": "united_arab_emirates",
    "emirates": "united_arab_emirates",
    "mexico": "mexico",
    "south korea": "south_korea",
    "korea": "south_korea",
    "brazil": "brazil",
    "united states": "united_states",
    "usa": "united_states",
    "us": "united_states",
    "america": "united_states",
    "france": "france",
    "united kingdom": "united_kingdom",
    "uk": "united_kingdom",
    "britain": "united_kingdom",
    "england": "united_kingdom",
    "singapore": "singapore",
    "japan": "japan",
    "germany": "germany",
    "australia": "australia",
}

CITY_ALIASES = {
    "new delhi": "new_delhi",
    "delhi": "new_delhi",
    "cairo": "cairo",
    "beijing": "beijing",
    "mumbai": "mumbai",
    "shanghai": "shanghai",
    "dubai": "dubai",
    "mexico city": "mexico_city",
    "chennai": "chennai",
    "seoul": "seoul",
    "bengaluru": "bengaluru",
    "bangalore": "bengaluru",
    "los angeles": "los_angeles",
    "kochi": "kochi",
    "sao paulo": "são_paulo",
    "new york": "new_york",
    "paris": "paris",
    "london": "london",
    "tokyo": "tokyo",
    "berlin": "berlin",
    "sydney": "sydney",
}

AQI_ALIASES = {
    "unhealthy for sensitive groups": "unhealthy_for_sensitive_groups",
    "sensitive groups": "unhealthy_for_sensitive_groups",
    "usg": "unhealthy_for_sensitive_groups",
    "very unhealthy": "very_unhealthy",
    "hazardous": "hazardous",
    "unhealthy": "unhealthy",
    "moderate": "moderate",
    "good": "good",
}

RES_RE = re.compile(r"\bRES[-\s]?(\d{1,4})\b", flags=re.IGNORECASE)
AQ_RE = re.compile(r"\bAQ[-\s]?(\d{1,5})\b", flags=re.IGNORECASE)
LIMIT_RE = re.compile(r"\b(?:top|bottom|lowest|highest|first)\s+(\d{1,3})\b", flags=re.IGNORECASE)


def _find_entities(norm_q: str, alias_map: dict[str, str]) -> list[str]:
    found: list[tuple[int, str]] = []
    seen: set[str] = set()
    for alias in sorted(alias_map.keys(), key=len, reverse=True):
        m = re.search(rf"\b{re.escape(alias)}\b", norm_q)
        if m:
            canon = alias_map[alias]
            if canon not in seen:
                seen.add(canon)
                found.append((m.start(), canon))
    found.sort(key=lambda pair: pair[0])
    return [c for _, c in found]


def classify_intent(question: str, session_context: dict[str, Any] | None = None) -> dict[str, Any]:
    norm = normalize_text(question)
    ctx = session_context or {}

    res_m = RES_RE.search(question)
    if res_m:
        rid = f"RES-{int(res_m.group(1)):04d}"
        return {"classification": "SUPPORTED", "intent": "explain_result", "parameters": {"result_id": rid}}

    aq_m = AQ_RE.search(question)
    if aq_m:
        rec_id = f"AQ-{int(aq_m.group(1)):05d}"
        return {"classification": "SUPPORTED", "intent": "explain_result", "parameters": {"record_id": rec_id}}

    if re.search(r"\bindia\b", norm) and re.search(r"\b(mass|share|weight|weighted|paradox|larger|total\s+pm2\.?5|despite)\b", norm):
        return {"classification": "SUPPORTED", "intent": "explain_sample_weight", "parameters": {}}
    if re.search(r"\b(sample\s+weight|sample\s+size|unequal\s+sample|mass\s+share|equal\s+weight)\b", norm):
        return {"classification": "SUPPORTED", "intent": "explain_sample_weight", "parameters": {}}

    if re.search(r"\b(limitation|limitations|weak\s+case|weak\s+cases|caveat|caveats|unsupported\s+uses?)\b", norm):
        return {"classification": "SUPPORTED", "intent": "explain_limitation", "parameters": {}}

    if re.search(r"\b(version|versions|freshness|stale|staleness|generated\s+at|generated\s+time|snapshot\s+date|manifest)\b", norm):
        return {"classification": "SUPPORTED", "intent": "get_data_freshness", "parameters": {}}

    if re.search(r"\bglobal\s+(average|mean|median|baseline)\b", norm):
        return {"classification": "SUPPORTED", "intent": "get_summary", "parameters": {}}

    if re.search(r"\b(method|methodology|baseline|spearman|stability|trimmed|min\s+group\s+size|validation|recalculation)\b", norm):
        return {"classification": "SUPPORTED", "intent": "explain_method", "parameters": {}}

    if re.search(r"\b(aqi|category|categories|tier|tiers|severity|hazardous|very\s+unhealthy|sensitive\s+groups)\b", norm) and not re.search(r"\bcompare\b", norm):
        statuses = _find_entities(norm, AQI_ALIASES)
        params = {"status_filter": statuses[0]} if len(statuses) == 1 else {}
        return {"classification": "SUPPORTED", "intent": "get_aqi_distribution", "parameters": params}

    countries = _find_entities(norm, COUNTRY_ALIASES)
    cities = _find_entities(norm, CITY_ALIASES)

    if re.search(r"\b(compare|comparison|versus|vs|difference\s+between|spread\s+between)\b", norm):
        if len(cities) >= 2:
            return {"classification": "SUPPORTED", "intent": "compare_groups", "parameters": {"group_level": "city", "group_a": cities[0], "group_b": cities[1]}}
        if len(countries) >= 2:
            return {"classification": "SUPPORTED", "intent": "compare_groups", "parameters": {"group_level": "country", "group_a": countries[0], "group_b": countries[1]}}
        if len(cities) == 1 or len(countries) == 1:
            one = cities[0] if len(cities) == 1 else countries[0]
            level = "city" if len(cities) == 1 else "country"
            return {
                "classification": "MISSING_PARAMETER",
                "intent": "compare_groups",
                "missing_parameter": "group_b",
                "reason": f"Please specify a second {level} to compare with {one.replace('_', ' ').title()}.",
            }
        return {
            "classification": "MISSING_PARAMETER",
            "intent": "compare_groups",
            "missing_parameter": "group_a, group_b",
            "reason": "Please name two represented countries (e.g., Egypt and Australia) or two cities (e.g., New Delhi and Kochi) to compare.",
        }

    if re.search(r"\b(evidence|prove|support|supports|explain\s+(a\s+|the\s+)?(result|finding|record|station))\b", norm):
        last_rid = ctx.get("last_result_id")
        if last_rid and re.search(r"\b(that|it|this|previous)\b", norm) and re.match(r"^RES-\d{4}$", str(last_rid)):
            return {"classification": "SUPPORTED", "intent": "explain_result", "parameters": {"result_id": str(last_rid)}}
        return {
            "classification": "MISSING_PARAMETER",
            "intent": "explain_result",
            "missing_parameter": "result_id",
            "reason": "Please provide a result ID (RES-0001 to RES-0045) or record ID (AQ-00001 to AQ-01800) to inspect its evidence.",
        }

    has_high = bool(re.search(r"\b(highest|top|worst|max|maximum|largest|leading|most\s+polluted|rank\s*1|#1)\b", norm))
    has_low = bool(re.search(r"\b(lowest|bottom|best|cleanest|min|minimum|least\s+polluted)\b", norm))
    has_rank_word = bool(re.search(r"\b(rank|ranking|rankings|extreme|extremes|average|mean)\b", norm))

    if has_high or has_low or has_rank_word:
        has_country = bool(re.search(r"\b(country|countries|nation|nations)\b", norm))
        has_city = bool(re.search(r"\b(city|cities|urban)\b", norm))
        has_station = bool(re.search(r"\b(station|stations|monitor|monitors|sensor|sensors)\b", norm))

        if sum([has_country, has_city, has_station]) == 0:
            if len(cities) == 1 and not countries:
                return {"classification": "SUPPORTED", "intent": "compare_groups", "parameters": {"group_level": "city", "group_a": cities[0], "group_b": "sydney" if cities[0] != "sydney" else "new_delhi"}}
            return {
                "classification": "AMBIGUOUS",
                "intent": "get_ranking",
                "reason": "Should I rank countries (14), cities (20), or extreme monitoring stations?",
                "clarification_options": [
                    "Which country has the highest synthetic average PM2.5 concentration?",
                    "Which represented cities have the highest and lowest comparative averages?",
                    "Show the top 5 stations with the highest PM2.5",
                ],
            }
        level = "station" if has_station else "city" if has_city else "country"
        if has_high and has_low:
            direction = "extremes"
            limit = 1
        elif has_low:
            direction = "lowest"
            lim_m = LIMIT_RE.search(norm)
            limit = int(lim_m.group(1)) if lim_m else 1
        else:
            direction = "highest"
            lim_m = LIMIT_RE.search(norm)
            if lim_m:
                limit = int(lim_m.group(1))
            elif re.search(r"\b(countries|cities|stations|monitors)\b", norm) and not re.search(r"\bwhich\s+(country|city)\b", norm):
                limit = 5
            else:
                limit = 1
        return {"classification": "SUPPORTED", "intent": "get_ranking", "parameters": {"group_level": level, "direction": direction, "limit": limit}}

    if re.search(r"\b(summary|summarize|overview|key\s+findings?|executive|highlights?|main\s+findings?|about\s+this\s+dataset)\b", norm):
        return {"classification": "SUPPORTED", "intent": "get_summary", "parameters": {}}

    if len(cities) == 1:
        return {
            "classification": "AMBIGUOUS",
            "intent": "compare_groups",
            "reason": f"What would you like to check for {cities[0].replace('_', ' ').title()}?",
            "clarification_options": [
                f"Compare {cities[0].replace('_', ' ').title()} and Sydney",
                "Which represented cities have the highest and lowest comparative averages?",
                "Summarize the approved Track A findings",
            ],
        }
    if len(countries) == 1:
        return {
            "classification": "AMBIGUOUS",
            "intent": "compare_groups",
            "reason": f"What would you like to check for {countries[0].replace('_', ' ').title()}?",
            "clarification_options": [
                f"Compare {countries[0].replace('_', ' ').title()} and Australia" if countries[0] != "australia" else "Compare Egypt and Australia",
                "Why does India contribute a larger share of total PM2.5 mass despite not having the highest country mean?",
                "Summarize the approved Track A findings",
            ],
        }

    return {
        "classification": "OUT_OF_SCOPE",
        "intent": None,
        "reason": "This question does not map to any approved Track A comparative query. Choose one of the supported questions below.",
    }
