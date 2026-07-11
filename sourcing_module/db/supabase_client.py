from typing import Any, Optional

from supabase import Client, create_client

from sourcing_module.config import SUPABASE_KEY, SUPABASE_URL

TABLE_NAME = "sourcing_companies"

_client: Optional[Client] = None


def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


def is_duplicate(
    sourcing_config_id: str,
    standardised_domain: Optional[str],
    company_linkedin_tag: Optional[str],
) -> bool:
    """Coalesce dedupe: a match on standardised_domain OR company_linkedin_tag,
    scoped to the same sourcing_config_id, counts as a duplicate."""
    client = get_client()

    if standardised_domain:
        result = (
            client.table(TABLE_NAME)
            .select("id")
            .eq("sourcing_config_id", sourcing_config_id)
            .eq("standardised_domain", standardised_domain)
            .limit(1)
            .execute()
        )
        if result.data:
            return True

    if company_linkedin_tag:
        result = (
            client.table(TABLE_NAME)
            .select("id")
            .eq("sourcing_config_id", sourcing_config_id)
            .eq("company_linkedin_tag", company_linkedin_tag)
            .limit(1)
            .execute()
        )
        if result.data:
            return True

    return False


def insert_company(company: dict[str, Any]) -> Optional[dict[str, Any]]:
    """Insert a row into sourcing_companies, skipping silently if it's a duplicate.

    Required keys: sourcing_config_id, standardised_domain, company_name
    Optional keys: company_linkedin_tag, geography, company_size, custom_fields

    Returns the inserted row, or None if skipped as a duplicate.
    """
    sourcing_config_id = company["sourcing_config_id"]
    standardised_domain = company.get("standardised_domain")
    company_linkedin_tag = company.get("company_linkedin_tag")

    if is_duplicate(sourcing_config_id, standardised_domain, company_linkedin_tag):
        return None

    client = get_client()
    result = client.table(TABLE_NAME).insert(company).execute()
    return result.data[0] if result.data else None
