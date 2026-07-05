from typing import Annotated

from fastapi import Depends, Query

from app.schemas.pagination import PaginationParams, SortOrder


def get_pagination_params(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    sort_by: Annotated[str | None, Query()] = None,
    sort_order: Annotated[SortOrder, Query()] = SortOrder.DESC,
    search: Annotated[str | None, Query(max_length=255)] = None,
) -> PaginationParams:
    return PaginationParams(
        page=page,
        page_size=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
    )


PaginationDep = Annotated[PaginationParams, Depends(get_pagination_params)]
