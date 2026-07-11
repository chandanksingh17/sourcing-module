from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class ICPConfig(BaseModel):
    """Market/segment/persona are passed through as-is; this module only
    reads market.market (or name) and segment.geos/free_text_qualifier, but
    stays tolerant of whatever else the ICP config contains."""

    model_config = ConfigDict(extra="allow")

    market: dict[str, Any] = {}
    segment: dict[str, Any] = {}
    persona: dict[str, Any] = {}


class DefaultInputs(BaseModel):
    model_config = ConfigDict(extra="allow")

    sourcing_config_id: str
    client_id: Optional[str] = None
    icp_config: ICPConfig


class ModuleInputs(BaseModel):
    model_config = ConfigDict(extra="allow")

    max_results_per_query: int = 20


class SourcingRequest(BaseModel):
    default_inputs: DefaultInputs
    module_inputs: Optional[ModuleInputs] = None


class SourcingResponse(BaseModel):
    status: str
    total_fetched: int
    total_normalized: int
    total_inserted: int
    total_skipped_duplicate: int
    total_failed: int
