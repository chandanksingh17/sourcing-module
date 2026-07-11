import uuid

from sourcing_module.db.supabase_client import insert_company


def test_insert_then_dedupe_skip():
    """This test hits your real Supabase table (requires SUPABASE_URL/SUPABASE_KEY
    in .env). It uses a fresh random domain each run so it never collides with
    prior test data, then inserts the same row twice to prove de-dupe works."""
    unique_suffix = uuid.uuid4().hex[:10]
    company = {
        "sourcing_config_id": "00000000-0000-0000-0000-000000000000",
        "standardised_domain": f"pytest-{unique_suffix}.com",
        "company_name": "Pytest Dedupe Test Co",
        "company_linkedin_tag": f"pytest-{unique_suffix}",
        "geography": "US",
        "company_size": "1-10",
        "custom_fields": {"source": "pytest"},
    }

    first_insert = insert_company(company)
    assert first_insert is not None
    assert first_insert["standardised_domain"] == company["standardised_domain"]

    second_insert = insert_company(company)
    assert second_insert is None
