from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from enterprise.source_knowledge import (
    CATALOGUE_VERSION,
    LIMITATION,
    get_section,
    list_sections,
    search_sections,
)
from enterprise.tenancy import WorkspaceAccess, clearance_allows, require_role

router = APIRouter()
ViewerAccessDep = Annotated[WorkspaceAccess, Depends(require_role("viewer"))]


class SourceSearchInput(BaseModel):
    query: str = Field(min_length=1, max_length=240)
    top_k: int = Field(default=3, ge=1, le=5, strict=True)


def _check_clearance(access: WorkspaceAccess) -> None:
    if not clearance_allows(access.data_clearance, "public"):
        raise HTTPException(status_code=403, detail="Public clearance is required.")


@router.get("/v1/workspaces/{workspace_id}/knowledge/sources")
def catalogue(access: ViewerAccessDep) -> dict:
    _check_clearance(access)
    return {
        "catalogue_version": CATALOGUE_VERSION,
        "limitation": LIMITATION,
        "sections": list_sections(),
    }


@router.get("/v1/workspaces/{workspace_id}/knowledge/sources/{section_id}")
def section(section_id: str, access: ViewerAccessDep) -> dict:
    _check_clearance(access)
    result = get_section(section_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Source section not found.")
    return {"section": result, "limitation": LIMITATION}


@router.post("/v1/workspaces/{workspace_id}/knowledge/search")
def search(body: SourceSearchInput, access: ViewerAccessDep) -> dict:
    _check_clearance(access)
    try:
        return search_sections(body.query, body.top_k)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
