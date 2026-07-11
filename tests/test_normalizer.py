from sourcing_module.normalizer.company_normalizer import (
    country_to_alpha2,
    extract_domain,
    normalize_google_maps_result,
    normalize_google_maps_results,
)


def test_extract_domain_strips_scheme_and_www():
    assert extract_domain("http://www.praxiscoffee.com/") == "praxiscoffee.com"


def test_extract_domain_handles_bare_domain():
    assert extract_domain("example-bare.com") == "example-bare.com"


def test_extract_domain_strips_path_and_query():
    assert extract_domain("https://www.somesite.co.uk/path?query=1") == "somesite.co.uk"


def test_extract_domain_none_for_empty_input():
    assert extract_domain(None) is None
    assert extract_domain("") is None


def test_country_to_alpha2_full_name():
    assert country_to_alpha2("Germany") == "DE"


def test_country_to_alpha2_abbreviation():
    assert country_to_alpha2("USA") == "US"


def test_country_to_alpha2_unrecognized_returns_none():
    assert country_to_alpha2("Wakanda") is None


def test_country_to_alpha2_none_input():
    assert country_to_alpha2(None) is None


def test_drops_result_missing_website():
    assert normalize_google_maps_result({"title": "No Website Co"}, "scid") is None


def test_drops_result_missing_title():
    assert normalize_google_maps_result({"website": "http://example.com"}, "scid") is None


def test_drops_result_with_empty_strings():
    assert normalize_google_maps_result({"title": "", "website": ""}, "scid") is None


def test_normalizes_minimal_valid_result():
    raw = {"title": "Bare Minimum Co", "website": "http://bareminimum.com"}
    result = normalize_google_maps_result(raw, "scid")
    assert result["standardised_domain"] == "bareminimum.com"
    assert result["company_name"] == "Bare Minimum Co"
    assert result["company_linkedin_tag"] is None
    assert result["geography"] is None
    assert result["company_size"] is None
    assert result["custom_fields"] == {}
    assert result["sourcing_config_id"] == "scid"


def test_batch_drops_bad_rows_keeps_good_ones():
    batch = [
        {"title": "Good Co", "website": "http://goodco.com", "country": "United States"},
        {"title": "No Website Co"},
        {"website": "http://notitle.com"},
        {"title": "Good Co 2", "website": "http://goodco2.com", "country": "Canada"},
    ]
    normalized = normalize_google_maps_results(batch, "scid")
    assert len(normalized) == 2
    assert normalized[0]["standardised_domain"] == "goodco.com"
    assert normalized[0]["geography"] == "US"
    assert normalized[1]["standardised_domain"] == "goodco2.com"
    assert normalized[1]["geography"] == "CA"
