"""
Base repository class.
Provides common CRUD operations for all repositories.
"""

from typing import Generic, TypeVar, Type, Optional, Any, List
from uuid import UUID
from sqlalchemy import select, update, delete, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase
from pydantic import BaseModel

from app.core.logging import get_logger

logger = get_logger(__name__)

# Type variables for generic repository
ModelType = TypeVar("ModelType", bound=DeclarativeBase)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """
    Base repository with common CRUD operations.
    
    Args:
        model: SQLAlchemy model class
        session: Database session
    """
    
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        """
        Initialize base repository.
        
        Args:
            model: SQLAlchemy model class
            session: Database session
        """
        self.model = model
        self.session = session
    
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
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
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
        query = select(self.model)
        
        # Apply filters
        if filters:
            conditions = []
            for field, value in filters.items():
                if hasattr(self.model, field):
                    conditions.append(getattr(self.model, field) == value)
            if conditions:
                query = query.where(and_(*conditions))
        
        # Apply ordering
        if order_by and hasattr(self.model, order_by):
            order_field = getattr(self.model, order_by)
            if order_desc:
                query = query.order_by(order_field.desc())
            else:
                query = query.order_by(order_field.asc())
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def create(
        self,
        obj_in: CreateSchemaType,
    ) -> ModelType:
        """
        Create a new record.
        
        Args:
            obj_in: Pydantic schema with creation data
            
        Returns:
            ModelType: Created record
        """
        obj_in_data = obj_in.model_dump() if isinstance(obj_in, BaseModel) else obj_in
        db_obj = self.model(**obj_in_data)
        
        self.session.add(db_obj)
        await self.session.flush()
        await self.session.refresh(db_obj)
        
        logger.info(f"Created {self.model.__name__} with id {db_obj.id}")
        return db_obj
    
    async def update(
        self,
        db_obj: ModelType,
        obj_in: UpdateSchemaType,
    ) -> ModelType:
        """
        Update an existing record.
        
        Args:
            db_obj: Existing database record
            obj_in: Pydantic schema with update data
            
        Returns:
            ModelType: Updated record
        """
        obj_data = obj_in.model_dump(exclude_unset=True) if isinstance(obj_in, BaseModel) else obj_in
        
        for field, value in obj_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        
        await self.session.flush()
        await self.session.refresh(db_obj)
        
        logger.info(f"Updated {self.model.__name__} with id {db_obj.id}")
        return db_obj
    
    async def delete(
        self,
        id: Any,
    ) -> Optional[ModelType]:
        """
        Delete a record by ID.
        
        Args:
            id: Record ID
            
        Returns:
            Optional[ModelType]: Deleted record if found, None otherwise
        """
        obj = await self.get(id)
        if obj:
            await self.session.execute(
                delete(self.model).where(self.model.id == id)
            )
            logger.info(f"Deleted {self.model.__name__} with id {id}")
        return obj
    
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
        query = select(func.count()).select(self.model)
        
        if filters:
            conditions = []
            for field, value in filters.items():
                if hasattr(self.model, field):
                    conditions.append(getattr(self.model, field) == value)
            if conditions:
                query = query.where(and_(*conditions))
        
        result = await self.session.execute(query)
        return result.scalar()
    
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
        result = await self.session.execute(
            select(func.count()).select(self.model).where(self.model.id == id)
        )
        return result.scalar() > 0
