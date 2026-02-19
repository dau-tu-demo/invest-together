"""Base CRUD repository interface using Protocol for structural subtyping."""

from typing import Protocol, TypeVar, runtime_checkable
from uuid import UUID

# Type variable for model types
TModel = TypeVar("TModel")


@runtime_checkable
class CRUDRepositoryProtocol(Protocol[TModel]):
    """Generic CRUD repository protocol.

    Uses Protocol for structural subtyping - implementations don't need to inherit.
    """

    async def get_by_id(self, entity_id: UUID) -> TModel | None:
        """Get entity by ID."""
        ...

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[TModel]:
        """Get all entities with pagination."""
        ...

    async def create(self, **kwargs) -> TModel:
        """Create a new entity."""
        ...

    async def update(self, entity_id: UUID, **kwargs) -> TModel | None:
        """Update an existing entity."""
        ...

    async def delete(self, entity_id: UUID) -> bool:
        """Delete an entity by ID."""
        ...

    async def exists(self, entity_id: UUID) -> bool:
        """Check if an entity exists."""
        ...
