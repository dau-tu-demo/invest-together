"""Base service interface using Protocol for structural subtyping."""

from typing import Protocol, TypeVar, runtime_checkable
from uuid import UUID

TCreateRequest = TypeVar("TCreateRequest")
TCreateResponse = TypeVar("TCreateResponse")
TDetailResponse = TypeVar("TDetailResponse")


@runtime_checkable
class CRUDServiceProtocol(Protocol[TCreateRequest, TCreateResponse, TDetailResponse]):
    """Generic CRUD service protocol.

    Uses Protocol for structural subtyping - implementations don't need to inherit.
    """

    async def create(self, request: TCreateRequest) -> TCreateResponse:
        """Create a new entity."""
        ...

    async def get_by_id(self, entity_id: UUID) -> TDetailResponse:
        """Get entity by ID.

        Raises:
            EntityNotFoundException: If entity not found.
        """
        ...

    async def delete(self, entity_id: UUID) -> bool:
        """Delete an entity by ID.

        Raises:
            EntityNotFoundException: If entity not found.
        """
        ...
