import logging
from typing import Any, Optional

import requests

from sourcing_module.config import SERPAPI_KEY

SERPAPI_ENDPOINT = "https://serpapi.com/search.json"

logger = logging.getLogger(__name__)


def build_search_queries(icp_config: dict[str, Any]) -> list[str]:
    """Turn an ICP config (market/segment/persona) into one Google Maps search
    query per target geography."""
    segment = icp_config.get("segment", {})
    market = icp_config.get("market", {})

    qualifier = (
        segment.get("free_text_qualifier") or market.get("market") or market.get("name") or "companies"
    )
    geos = segment.get("geos") or ["United States"]

    return [f"{qualifier} in {geo}" for geo in geos]


def search_google_maps(
    query: str,
    api_key: Optional[str] = None,
    max_results: int = 20,
) -> list[dict[str, Any]]:
    """Query SerpApi's Google Maps engine for a single search string, paginating
    until max_results is reached or results run out. Returns raw SerpApi
    local_results entries, untouched."""
    api_key = api_key or SERPAPI_KEY
    if not api_key:
        raise RuntimeError("SERPAPI_KEY is not set")

    results: list[dict[str, Any]] = []
    params = {
        "engine": "google_maps",
        "q": query,
        "type": "search",
        "api_key": api_key,
    }
    next_page_token = None

    while len(results) < max_results:
        if next_page_token:
            params["next_page_token"] = next_page_token

        response = requests.get(SERPAPI_ENDPOINT, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        local_results = data.get("local_results", [])
        if not local_results:
            break

        results.extend(local_results)
        next_page_token = data.get("serpapi_pagination", {}).get("next_page_token")
        if not next_page_token:
            break

    return results[:max_results]


def fetch_companies_for_icp(
    icp_config: dict[str, Any],
    max_results_per_query: int = 20,
    api_key: Optional[str] = None,
) -> list[dict[str, Any]]:
    """Run one Google Maps search per target geo in the ICP config and return
    the combined raw results. A failure on one geo's query (e.g. a transient
    SerpApi timeout) is logged and skipped rather than aborting the whole run
    — the remaining geos still get searched, and a retriggered run will
    simply try that geo again."""
    all_results: list[dict[str, Any]] = []
    for query in build_search_queries(icp_config):
        try:
            all_results.extend(search_google_maps(query, api_key=api_key, max_results=max_results_per_query))
        except requests.RequestException:
            logger.exception("Google Maps search failed for query %r, skipping", query)
    return all_results
