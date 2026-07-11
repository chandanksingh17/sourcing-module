import logging

from fastapi import FastAPI

from sourcing_module.db.supabase_client import insert_company
from sourcing_module.models.schemas import SourcingRequest, SourcingResponse
from sourcing_module.normalizer.company_normalizer import normalize_google_maps_results
from sourcing_module.scraper.google_maps import fetch_companies_for_icp

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Google Maps Sourcing Module")


@app.post("/run", response_model=SourcingResponse)
def run_sourcing_module(request: SourcingRequest) -> SourcingResponse:
    sourcing_config_id = request.default_inputs.sourcing_config_id
    icp_config = request.default_inputs.icp_config.model_dump()
    max_results_per_query = (
        request.module_inputs.max_results_per_query if request.module_inputs else 20
    )

    raw_results = fetch_companies_for_icp(icp_config, max_results_per_query=max_results_per_query)
    normalized_rows = normalize_google_maps_results(raw_results, sourcing_config_id)

    total_inserted = 0
    total_skipped_duplicate = 0
    total_failed = 0
    for row in normalized_rows:
        try:
            result = insert_company(row)
        except Exception:
            logger.exception(
                "Insert failed for domain %r, sourcing_config_id %r — will retry on next run",
                row.get("standardised_domain"),
                sourcing_config_id,
            )
            total_failed += 1
            continue

        if result is None:
            total_skipped_duplicate += 1
        else:
            total_inserted += 1

    logger.info(
        "Run complete for sourcing_config_id %r: fetched=%d normalized=%d inserted=%d skipped_duplicate=%d failed=%d",
        sourcing_config_id,
        len(raw_results),
        len(normalized_rows),
        total_inserted,
        total_skipped_duplicate,
        total_failed,
    )

    return SourcingResponse(
        status="success" if total_failed == 0 else "partial_failure",
        total_fetched=len(raw_results),
        total_normalized=len(normalized_rows),
        total_inserted=total_inserted,
        total_skipped_duplicate=total_skipped_duplicate,
        total_failed=total_failed,
    )
