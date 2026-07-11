from sourcing_module.scraper.google_maps import build_search_queries


def test_uses_free_text_qualifier_and_geos():
    config = {"segment": {"free_text_qualifier": "Bakeries", "geos": ["Toronto", "Vancouver"]}}
    assert build_search_queries(config) == ["Bakeries in Toronto", "Bakeries in Vancouver"]


def test_falls_back_to_market_market():
    config = {"market": {"market": "Independent bakeries"}, "segment": {"geos": ["Toronto"]}}
    assert build_search_queries(config) == ["Independent bakeries in Toronto"]


def test_falls_back_to_market_name():
    config = {"market": {"name": "Bakeries ICP"}, "segment": {"geos": ["Toronto"]}}
    assert build_search_queries(config) == ["Bakeries ICP in Toronto"]


def test_missing_geos_defaults_to_united_states():
    config = {"segment": {"free_text_qualifier": "Bakeries"}}
    assert build_search_queries(config) == ["Bakeries in United States"]


def test_empty_geos_list_defaults_to_united_states():
    config = {"segment": {"free_text_qualifier": "Bakeries", "geos": []}}
    assert build_search_queries(config) == ["Bakeries in United States"]


def test_completely_empty_icp_config_does_not_produce_none_literal():
    assert build_search_queries({}) == ["companies in United States"]


def test_empty_market_and_segment_does_not_produce_none_literal():
    assert build_search_queries({"market": {}, "segment": {}}) == ["companies in United States"]


def test_persona_is_ignored_for_query_building():
    config = {
        "market": {"market": "Bakeries"},
        "segment": {"geos": ["Toronto"]},
        "persona": {"job_titles": ["CEO", "Owner"]},
    }
    assert build_search_queries(config) == ["Bakeries in Toronto"]
