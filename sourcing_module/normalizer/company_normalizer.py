from typing import Any, Optional
from urllib.parse import urlparse

import pycountry


def extract_domain(website: Optional[str]) -> Optional[str]:
    """Reduce a raw website URL down to a bare domain, e.g.
    'http://www.praxiscoffee.com/' -> 'praxiscoffee.com'."""
    if not website:
        return None

    url = website if "://" in website else f"http://{website}"
    domain = urlparse(url).netloc.lower()

    if domain.startswith("www."):
        domain = domain[4:]

    domain = domain.split(":")[0]  # drop a port, if present
    return domain or None


def country_to_alpha2(country_name: Optional[str]) -> Optional[str]:
    """Convert a full country name (e.g. 'United States') to its 2-letter
    ISO code (e.g. 'US'). Returns None if it can't be resolved."""
    if not country_name:
        return None

    try:
        return pycountry.countries.search_fuzzy(country_name)[0].alpha_2
    except LookupError:
        return None


def normalize_google_maps_result(
    raw: dict[str, Any],
    sourcing_config_id: str,
) -> Optional[dict[str, Any]]:
    """Map one raw SerpApi Google Maps local_result into the sourcing_companies
    output schema. Returns None if the row fails the drop-gate (missing a
    required field), so the caller can skip it."""
    standardised_domain = extract_domain(raw.get("website"))
    company_name = raw.get("title")

    if not standardised_domain or not company_name:
        return None

    custom_fields = {
        "rating": raw.get("rating"),
        "reviews": raw.get("reviews"),
        "phone": raw.get("phone"),
        "category": raw.get("type"),
        "address": raw.get("address"),
        "price": raw.get("price"),
        "hours": raw.get("hours"),
        "description": raw.get("description"),
        "gps_coordinates": raw.get("gps_coordinates"),
        "place_id": raw.get("place_id"),
    }
    custom_fields = {k: v for k, v in custom_fields.items() if v is not None}

    return {
        "sourcing_config_id": sourcing_config_id,
        "standardised_domain": standardised_domain,
        "company_name": company_name,
        "company_linkedin_tag": None,  # Google Maps doesn't surface this
        "geography": country_to_alpha2(raw.get("country")),
        "company_size": None,  # Google Maps doesn't surface employee counts
        "custom_fields": custom_fields,
    }


def normalize_google_maps_results(
    raw_results: list[dict[str, Any]],
    sourcing_config_id: str,
) -> list[dict[str, Any]]:
    """Normalize a batch of raw results, silently dropping any that fail
    the required-field gate."""
    normalized = (normalize_google_maps_result(raw, sourcing_config_id) for raw in raw_results)
    return [row for row in normalized if row is not None]
