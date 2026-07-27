"""
Base service class.
Provides business logic layer between API and repository.
"""

from typing import Generic, TypeVar, Type, Optional, Any, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from app.core.logging import get_logger

logger = get_logger(__name__)

# Type variables for generic service
ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)
RepositoryType = TypeVar("RepositoryType")


class BaseService(Generic[ModelType, CreateSchemaType, UpdateSchemaType, RepositoryType]):
    """
    Base service with common business logic.
    
    Args:
        repository: Repository instance
    """
    
    def __init__(self, repository: RepositoryType):
        """
        Initialize base service.
        
        Args:
            repository: Repository instance
        """
        self.repository = repository
    
    async def get(
        self,
        id: Any,
    ) -> Optional[ModelType]:
        """
        Get a single record by ID.
        
        Args:
            id: Record ID
            
        Returns:
            Optional[ModelType]: Record if found, None otherwise
        """
        return await self.repository.get(id)
    
    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[dict[str, Any]] = None,
        order_by: Optional[str] = None,
        order_desc: bool = False,
    ) -> List[ModelType]:
        """
        Get multiple records with pagination and filtering.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            filters: Dictionary of field filters
            order_by: Field to order by
            order_desc: Order descending if True
            
        Returns:
            List[ModelType]: List of records
        """
        return await self.repository.get_multi(
            skip=skip,
            limit=limit,
            filters=filters,
            order_by=order_by,
            order_desc=order_desc,
        )
    
    async def create(
        self,
        obj_in: CreateSchemaType,
    ) -> ModelType:
        """
        Create a new record with business logic validation.
        
        Args:
            obj_in: Pydantic schema with creation data
            
        Returns:
            ModelType: Created record
        """
        # Override in child classes for custom business logic
        return await self.repository.create(obj_in)
    
    async def update(
        self,
        id: Any,
        obj_in: UpdateSchemaType,
    ) -> Optional[ModelType]:
        """
        Update an existing record with business logic validation.
        
        Args:
            id: Record ID
            obj_in: Pydantic schema with update data
            
        Returns:
            Optional[ModelType]: Updated record if found, None otherwise
        """
        # Override in child classes for custom business logic
        db_obj = await self.repository.get(id)
        if not db_obj:
            return None
        return await self.repository.update(db_obj, obj_in)
    
    async def delete(
        self,
        id: Any,
    ) -> Optional[ModelType]:
        """
        Delete a record with business logic validation.
        
        Args:
            id: Record ID
            
        Returns:
            Optional[ModelType]: Deleted record if found, None otherwise
        """
        # Override in child classes for custom business logic
        return await self.repository.delete(id)
    
    async def count(
        self,
        filters: Optional[dict[str, Any]] = None,
    ) -> int:
        """
        Count records with optional filters.
        
        Args:
            filters: Dictionary of field filters
            
        Returns:
            int: Number of records
        """
        return await self.repository.count(filters=filters)
    
    async def exists(
        self,
        id: Any,
    ) -> bool:
        """
        Check if a record exists by ID.
        
        Args:
            id: Record ID
            
        Returns:
            bool: True if record exists, False otherwise
        """
        return await self.repository.exists(id)
