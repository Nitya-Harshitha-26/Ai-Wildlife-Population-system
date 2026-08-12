"""
SQLAlchemy ORM Models for Wildlife Population Intelligence System
Milestone 1 Database Schema

This module contains all SQLAlchemy ORM models for the PostgreSQL database,
following the database architecture defined in the Database Architecture Document.
"""

from datetime import datetime
from uuid import uuid4
from typing import Optional, List, Dict, Any
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Text, 
    DECIMAL, BigInteger, ForeignKey, CheckConstraint, 
    UniqueConstraint, Index, event, func, text
)
from geoalchemy2 import Geography as GEOGRAPHY
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, 
    relationship, validates
)
from sqlalchemy.ext.hybrid import hybrid_property


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


class TimestampMixin:
    """Mixin for created_at and updated_at timestamps."""
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class SoftDeleteMixin:
    """Mixin for soft delete functionality."""
    
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, 
        nullable=True,
        index=True
    )
    
    @hybrid_property
    def is_deleted(self) -> bool:
        """Check if record is soft-deleted."""
        return self.deleted_at is not None
    
    def soft_delete(self) -> None:
        """Mark record as deleted."""
        self.deleted_at = datetime.utcnow()
    
    def restore(self) -> None:
        """Restore soft-deleted record."""
        self.deleted_at = None


# =============================================================================
# Authentication and Authorization Models
# =============================================================================

class Role(Base):
    """System roles for Role-Based Access Control (RBAC)."""
    
    __tablename__ = 'roles'
    
    id: Mapped[str] = mapped_column(
        String(50), 
        primary_key=True
    )
    name: Mapped[str] = mapped_column(
        String(100), 
        unique=True, 
        nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text)
    is_system: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    users: Mapped[List["User"]] = relationship(
        "User", 
        back_populates="role"
    )
    role_permissions: Mapped[List["RolePermission"]] = relationship(
        "RolePermission", 
        back_populates="role",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_roles_name', 'name'),
        Index('idx_roles_is_system', 'is_system'),
    )
    
    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name={self.name})>"


class Permission(Base):
    """Granular permissions for access control."""
    
    __tablename__ = 'permissions'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    name: Mapped[str] = mapped_column(
        String(100), 
        unique=True, 
        nullable=False
    )
    resource: Mapped[str] = mapped_column(
        String(50), 
        nullable=False
    )
    action: Mapped[str] = mapped_column(
        String(50), 
        nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Relationships
    role_permissions: Mapped[List["RolePermission"]] = relationship(
        "RolePermission", 
        back_populates="permission",
        cascade="all, delete-orphan"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_permissions_name', 'name'),
        Index('idx_permissions_resource', 'resource'),
        Index('idx_permissions_action', 'action'),
        Index('idx_permissions_resource_action', 'resource', 'action'),
    )
    
    def __repr__(self) -> str:
        return f"<Permission(id={self.id}, name={self.name})>"


class RolePermission(Base):
    """Many-to-many relationship between roles and permissions."""
    
    __tablename__ = 'role_permissions'
    
    role_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey('roles.id', ondelete='CASCADE', onupdate='CASCADE'),
        primary_key=True
    )
    permission_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('permissions.id', ondelete='CASCADE', onupdate='CASCADE'),
        primary_key=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    role: Mapped["Role"] = relationship(
        "Role", 
        back_populates="role_permissions"
    )
    permission: Mapped["Permission"] = relationship(
        "Permission", 
        back_populates="role_permissions"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_role_permissions_permission_id', 'permission_id'),
    )
    
    def __repr__(self) -> str:
        return f"<RolePermission(role_id={self.role_id}, permission_id={self.permission_id})>"


class User(Base, TimestampMixin, SoftDeleteMixin):
    """User accounts and authentication data."""
    
    __tablename__ = 'users'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    email: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False
    )
    password_hash: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    first_name: Mapped[str] = mapped_column(
        String(100), 
        nullable=False
    )
    last_name: Mapped[str] = mapped_column(
        String(100), 
        nullable=False
    )
    role_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey('roles.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    organization: Mapped[Optional[str]] = mapped_column(String(255))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(
        Boolean, 
        default=True, 
        nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    mfa_enabled: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    mfa_secret: Mapped[Optional[str]] = mapped_column(String(255))
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime)
    failed_login_attempts: Mapped[int] = mapped_column(
        Integer, 
        default=0, 
        nullable=False
    )
    locked_until: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Relationships
    role: Mapped["Role"] = relationship(
        "Role", 
        back_populates="users"
    )
    created_surveys: Mapped[List["Survey"]] = relationship(
        "Survey", 
        back_populates="created_by_user",
        foreign_keys="[Survey.created_by]"
    )
    observations: Mapped[List["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="observed_by_user",
        foreign_keys="[WildlifeObservation.observed_by]"
    )
    sessions: Mapped[List["UserSession"]] = relationship(
        "UserSession", 
        back_populates="user",
        cascade="all, delete-orphan"
    )
    verified_observations: Mapped[List["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="verified_by_user",
        foreign_keys="[WildlifeObservation.verified_by]"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog", 
        back_populates="user"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_users_email', 'email'),
        Index('idx_users_role_id', 'role_id'),
        Index('idx_users_is_active', 'is_active'),
        Index('idx_users_organization', 'organization'),
        Index('idx_users_created_at', 'created_at'),
        CheckConstraint('is_active IN (true, false)', name='ck_users_is_active'),
        CheckConstraint('is_verified IN (true, false)', name='ck_users_is_verified'),
        CheckConstraint('mfa_enabled IN (true, false)', name='ck_users_mfa_enabled'),
        CheckConstraint('failed_login_attempts >= 0', name='ck_users_failed_login_attempts'),
    )
    
    @validates('email')
    def validate_email(self, key: str, email: str) -> str:
        """Validate email format."""
        if '@' not in email:
            raise ValueError("Invalid email format")
        return email.lower()
    
    @property
    def full_name(self) -> str:
        """Get user's full name."""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_locked(self) -> bool:
        """Check if account is locked."""
        if not self.locked_until:
            return False
        return datetime.utcnow() < self.locked_until
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email}, role_id={self.role_id})>"


class UserSession(Base):
    """Active user session data for authentication."""
    
    __tablename__ = 'user_sessions'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    user_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('users.id', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False
    )
    token_hash: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False
    )
    ip_address: Mapped[Optional[str]] = mapped_column(INET)
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    device_info: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship(
        "User", 
        back_populates="sessions"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_user_sessions_user_id', 'user_id'),
        Index('idx_user_sessions_token_hash', 'token_hash'),
        Index('idx_user_sessions_expires_at', 'expires_at'),
        Index('idx_user_sessions_created_at', 'created_at'),
    )
    
    @property
    def is_expired(self) -> bool:
        """Check if session is expired."""
        return datetime.utcnow() > self.expires_at
    
    def __repr__(self) -> str:
        return f"<UserSession(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"


# =============================================================================
# Survey and Monitoring Site Models
# =============================================================================

class Survey(Base, TimestampMixin, SoftDeleteMixin):
    """Wildlife survey definitions and metadata."""
    
    __tablename__ = 'surveys'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text)
    created_by: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('users.id', ondelete='SET NULL', onupdate='CASCADE')
    )
    start_date: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False
    )
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(
        String(50), 
        default='active', 
        nullable=False
    )
    objective: Mapped[Optional[str]] = mapped_column(Text)
    methodology: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    created_by_user: Mapped[Optional["User"]] = relationship(
        "User", 
        back_populates="created_surveys",
        foreign_keys=[created_by]
    )
    monitoring_sites: Mapped[List["MonitoringSite"]] = relationship(
        "MonitoringSite", 
        back_populates="survey",
        cascade="all, delete-orphan"
    )
    observations: Mapped[List["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="survey",
        cascade="all, delete-orphan"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_surveys_created_by', 'created_by'),
        Index('idx_surveys_status', 'status'),
        Index('idx_surveys_dates', 'start_date', 'end_date'),
        Index('idx_surveys_name', 'name'),
        CheckConstraint(
            "status IN ('active', 'completed', 'archived', 'paused')", 
            name='ck_surveys_status'
        ),
        CheckConstraint(
            "end_date IS NULL OR end_date >= start_date", 
            name='ck_surveys_date_range'
        ),
    )
    
    @validates('end_date')
    def validate_end_date(self, key: str, end_date: Optional[datetime]) -> Optional[datetime]:
        """Validate end date is after start date."""
        if end_date and self.start_date and end_date < self.start_date:
            raise ValueError("End date must be after start date")
        return end_date
    
    @property
    def is_active(self) -> bool:
        """Check if survey is currently active."""
        now = datetime.utcnow()
        return (
            self.status == 'active' and 
            self.start_date <= now and 
            (self.end_date is None or self.end_date >= now)
        )
    
    def __repr__(self) -> str:
        return f"<Survey(id={self.id}, name={self.name}, status={self.status})>"


class MonitoringSite(Base, TimestampMixin, SoftDeleteMixin):
    """Geographic monitoring site information with geospatial data."""
    
    __tablename__ = 'monitoring_sites'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    survey_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('surveys.id', ondelete='CASCADE', onupdate='CASCADE'),
        nullable=False
    )
    name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(Text)
    location: Mapped[str] = mapped_column(
        GEOGRAPHY('POINT', srid=4326, spatial_index=False), 
        nullable=False
    )
    habitat_type: Mapped[Optional[str]] = mapped_column(String(100))
    protected_area: Mapped[Optional[str]] = mapped_column(String(255))
    elevation_meters: Mapped[Optional[int]] = mapped_column(Integer)
    area_size_hectares: Mapped[Optional[DECIMAL]] = mapped_column(DECIMAL(10, 2))
    climate_zone: Mapped[Optional[str]] = mapped_column(String(50))
    accessibility: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Relationships
    survey: Mapped["Survey"] = relationship(
        "Survey", 
        back_populates="monitoring_sites"
    )
    camera_traps: Mapped[List["CameraTrap"]] = relationship(
        "CameraTrap", 
        back_populates="site",
        cascade="all, delete-orphan"
    )
    audio_sensors: Mapped[List["AudioSensor"]] = relationship(
        "AudioSensor", 
        back_populates="site",
        cascade="all, delete-orphan"
    )
    observations: Mapped[List["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="site",
        cascade="all, delete-orphan"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_monitoring_sites_survey_id', 'survey_id'),
        Index('idx_monitoring_sites_location', 'location', postgresql_using='gist'),
        Index('idx_monitoring_sites_habitat_type', 'habitat_type'),
        Index('idx_monitoring_sites_protected_area', 'protected_area'),
        CheckConstraint(
            'elevation_meters IS NULL OR elevation_meters >= 0', 
            name='ck_monitoring_sites_elevation'
        ),
        CheckConstraint(
            'area_size_hectares IS NULL OR area_size_hectares > 0', 
            name='ck_monitoring_sites_area'
        ),
    )
    
    @validates('elevation_meters')
    def validate_elevation(self, key: str, elevation: Optional[int]) -> Optional[int]:
        """Validate elevation is non-negative."""
        if elevation is not None and elevation < 0:
            raise ValueError("Elevation must be non-negative")
        return elevation
    
    @validates('area_size_hectares')
    def validate_area_size(self, key: str, area: Optional[DECIMAL]) -> Optional[DECIMAL]:
        """Validate area size is positive."""
        if area is not None and area <= 0:
            raise ValueError("Area size must be positive")
        return area
    
    def __repr__(self) -> str:
        return f"<MonitoringSite(id={self.id}, name={self.name}, survey_id={self.survey_id})>"


# =============================================================================
# Device Models
# =============================================================================

class CameraTrap(Base, TimestampMixin, SoftDeleteMixin):
    """Camera trap device configurations and metadata."""
    
    __tablename__ = 'camera_traps'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    site_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('monitoring_sites.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    device_name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    serial_number: Mapped[Optional[str]] = mapped_column(
        String(100), 
        unique=True
    )
    manufacturer: Mapped[Optional[str]] = mapped_column(String(100))
    model: Mapped[Optional[str]] = mapped_column(String(100))
    installation_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(
        String(50), 
        default='active', 
        nullable=False
    )
    last_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime)
    next_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime)
    configuration: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    location_offset: Mapped[Optional[str]] = mapped_column(
        GEOGRAPHY('POINT', srid=4326, spatial_index=False)
    )
    
    # Relationships
    site: Mapped["MonitoringSite"] = relationship(
        "MonitoringSite", 
        back_populates="camera_traps"
    )
    images: Mapped[List["WildlifeImage"]] = relationship(
        "WildlifeImage", 
        back_populates="device",
        cascade="all, delete-orphan"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_camera_traps_site_id', 'site_id'),
        Index('idx_camera_traps_serial_number', 'serial_number'),
        Index('idx_camera_traps_status', 'status'),
        Index('idx_camera_traps_location_offset', 'location_offset', postgresql_using='gist'),
        CheckConstraint(
            "status IN ('active', 'inactive', 'maintenance', 'retired', 'malfunction')", 
            name='ck_camera_traps_status'
        ),
    )
    
    @property
    def is_maintenance_due(self) -> bool:
        """Check if maintenance is due."""
        if not self.next_maintenance:
            return False
        return datetime.utcnow() >= self.next_maintenance
    
    def __repr__(self) -> str:
        return f"<CameraTrap(id={self.id}, device_name={self.device_name}, status={self.status})>"


class AudioSensor(Base, TimestampMixin, SoftDeleteMixin):
    """Audio sensor device configurations and metadata."""
    
    __tablename__ = 'audio_sensors'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    site_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('monitoring_sites.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    device_name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    serial_number: Mapped[Optional[str]] = mapped_column(
        String(100), 
        unique=True
    )
    manufacturer: Mapped[Optional[str]] = mapped_column(String(100))
    model: Mapped[Optional[str]] = mapped_column(String(100))
    installation_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(
        String(50), 
        default='active', 
        nullable=False
    )
    last_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime)
    next_maintenance: Mapped[Optional[datetime]] = mapped_column(DateTime)
    configuration: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    location_offset: Mapped[Optional[str]] = mapped_column(
        GEOGRAPHY('POINT', srid=4326, spatial_index=False)
    )
    
    # Relationships
    site: Mapped["MonitoringSite"] = relationship(
        "MonitoringSite", 
        back_populates="audio_sensors"
    )
    audio_recordings: Mapped[List["WildlifeAudio"]] = relationship(
        "WildlifeAudio", 
        back_populates="device",
        cascade="all, delete-orphan"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_audio_sensors_site_id', 'site_id'),
        Index('idx_audio_sensors_serial_number', 'serial_number'),
        Index('idx_audio_sensors_status', 'status'),
        Index('idx_audio_sensors_location_offset', 'location_offset', postgresql_using='gist'),
        CheckConstraint(
            "status IN ('active', 'inactive', 'maintenance', 'retired', 'malfunction')", 
            name='ck_audio_sensors_status'
        ),
    )
    
    @property
    def is_maintenance_due(self) -> bool:
        """Check if maintenance is due."""
        if not self.next_maintenance:
            return False
        return datetime.utcnow() >= self.next_maintenance
    
    def __repr__(self) -> str:
        return f"<AudioSensor(id={self.id}, device_name={self.device_name}, status={self.status})>"


# =============================================================================
# Observation and Media Models
# =============================================================================

class WildlifeObservation(Base, TimestampMixin, SoftDeleteMixin):
    """Wildlife observation records linking to surveys, sites, and species."""
    
    __tablename__ = 'wildlife_observations'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    survey_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('surveys.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    site_id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('monitoring_sites.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    observed_by: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('users.id', ondelete='RESTRICT', onupdate='CASCADE'),
        nullable=False
    )
    observation_date: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False
    )
    observation_type: Mapped[str] = mapped_column(
        String(50), 
        nullable=False
    )
    species_id: Mapped[Optional[str]] = mapped_column(
        String(100), 
        ForeignKey('species.id', ondelete='RESTRICT', onupdate='CASCADE')
    )
    count: Mapped[int] = mapped_column(
        Integer, 
        default=1, 
        nullable=False
    )
    confidence: Mapped[Optional[DECIMAL]] = mapped_column(DECIMAL(5, 4))
    sex: Mapped[Optional[str]] = mapped_column(String(20))
    age_class: Mapped[Optional[str]] = mapped_column(String(50))
    behavior: Mapped[Optional[str]] = mapped_column(String(100))
    weather_conditions: Mapped[Optional[str]] = mapped_column(String(100))
    notes: Mapped[Optional[str]] = mapped_column(Text)
    verified: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    verified_by: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('users.id', ondelete='SET NULL', onupdate='CASCADE')
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Relationships
    survey: Mapped["Survey"] = relationship(
        "Survey", 
        back_populates="observations"
    )
    site: Mapped["MonitoringSite"] = relationship(
        "MonitoringSite", 
        back_populates="observations"
    )
    observed_by_user: Mapped["User"] = relationship(
        "User", 
        back_populates="observations",
        foreign_keys=[observed_by]
    )
    species: Mapped[Optional["Species"]] = relationship(
        "Species"
    )
    verified_by_user: Mapped[Optional["User"]] = relationship(
        "User", 
        back_populates="verified_observations",
        foreign_keys=[verified_by]
    )
    image: Mapped[Optional["WildlifeImage"]] = relationship(
        "WildlifeImage", 
        back_populates="observation",
        uselist=False,
        cascade="all, delete-orphan"
    )
    audio: Mapped[Optional["WildlifeAudio"]] = relationship(
        "WildlifeAudio", 
        back_populates="observation",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_observations_survey_id', 'survey_id'),
        Index('idx_observations_site_id', 'site_id'),
        Index('idx_observations_observed_by', 'observed_by'),
        Index('idx_observations_species_id', 'species_id'),
        Index('idx_observations_observation_date', 'observation_date'),
        Index('idx_observations_observation_type', 'observation_type'),
        Index('idx_observations_verified', 'verified'),
        Index('idx_observations_survey_site_date', 'survey_id', 'site_id', 'observation_date'),
        CheckConstraint(
            "observation_type IN ('visual', 'image', 'audio', 'camera_trap', 'drone')", 
            name='ck_observations_type'
        ),
        CheckConstraint('count > 0', name='ck_observations_count'),
        CheckConstraint(
            'confidence IS NULL OR confidence BETWEEN 0 AND 1', 
            name='ck_observations_confidence'
        ),
        CheckConstraint(
            "sex IS NULL OR sex IN ('male', 'female', 'unknown', 'hermaphrodite')", 
            name='ck_observations_sex'
        ),
        CheckConstraint('verified IN (true, false)', name='ck_observations_verified'),
    )
    
    @validates('count')
    def validate_count(self, key: str, count: int) -> int:
        """Validate count is positive."""
        if count <= 0:
            raise ValueError("Count must be positive")
        return count
    
    @validates('confidence')
    def validate_confidence(self, key: str, confidence: Optional[DECIMAL]) -> Optional[DECIMAL]:
        """Validate confidence is between 0 and 1."""
        if confidence is not None and (confidence < 0 or confidence > 1):
            raise ValueError("Confidence must be between 0 and 1")
        return confidence
    
    def __repr__(self) -> str:
        return f"<WildlifeObservation(id={self.id}, observation_date={self.observation_date}, species_id={self.species_id})>"


class WildlifeImage(Base, TimestampMixin, SoftDeleteMixin):
    """Wildlife image metadata and references to storage."""
    
    __tablename__ = 'wildlife_images'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    observation_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('wildlife_observations.id', ondelete='CASCADE', onupdate='CASCADE'),
        unique=True
    )
    device_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('camera_traps.id', ondelete='SET NULL', onupdate='CASCADE')
    )
    file_name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    file_path: Mapped[str] = mapped_column(
        String(500), 
        nullable=False
    )
    file_size_bytes: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False
    )
    mime_type: Mapped[str] = mapped_column(
        String(100), 
        nullable=False
    )
    width: Mapped[Optional[int]] = mapped_column(Integer)
    height: Mapped[Optional[int]] = mapped_column(Integer)
    capture_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    gps_coordinates: Mapped[Optional[str]] = mapped_column(
        GEOGRAPHY('POINT', srid=4326, spatial_index=False)
    )
    camera_settings: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    exif_data: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    upload_status: Mapped[str] = mapped_column(
        String(50), 
        default='pending', 
        nullable=False
    )
    processing_status: Mapped[str] = mapped_column(
        String(50), 
        default='pending', 
        nullable=False
    )
    quality_score: Mapped[Optional[DECIMAL]] = mapped_column(DECIMAL(3, 2))
    
    # Relationships
    observation: Mapped[Optional["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="image"
    )
    device: Mapped[Optional["CameraTrap"]] = relationship(
        "CameraTrap", 
        back_populates="images"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_wildlife_images_observation_id', 'observation_id'),
        Index('idx_wildlife_images_device_id', 'device_id'),
        Index('idx_wildlife_images_capture_date', 'capture_date'),
        Index('idx_wildlife_images_gps_coordinates', 'gps_coordinates', postgresql_using='gist'),
        Index('idx_wildlife_images_upload_status', 'upload_status'),
        Index('idx_wildlife_images_processing_status', 'processing_status'),
        CheckConstraint('file_size_bytes > 0', name='ck_images_file_size'),
        CheckConstraint('width IS NULL OR width > 0', name='ck_images_width'),
        CheckConstraint('height IS NULL OR height > 0', name='ck_images_height'),
        CheckConstraint(
            "upload_status IN ('pending', 'uploading', 'completed', 'failed')", 
            name='ck_images_upload_status'
        ),
        CheckConstraint(
            "processing_status IN ('pending', 'processing', 'completed', 'failed')", 
            name='ck_images_processing_status'
        ),
        CheckConstraint(
            'quality_score IS NULL OR quality_score BETWEEN 0 AND 1', 
            name='ck_images_quality_score'
        ),
    )
    
    @validates('file_size_bytes')
    def validate_file_size(self, key: str, size: int) -> int:
        """Validate file size is positive."""
        if size <= 0:
            raise ValueError("File size must be positive")
        return size
    
    def __repr__(self) -> str:
        return f"<WildlifeImage(id={self.id}, file_name={self.file_name}, upload_status={self.upload_status})>"


class WildlifeAudio(Base, TimestampMixin, SoftDeleteMixin):
    """Wildlife audio recording metadata and references to storage."""
    
    __tablename__ = 'wildlife_audio'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    observation_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('wildlife_observations.id', ondelete='CASCADE', onupdate='CASCADE'),
        unique=True
    )
    device_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('audio_sensors.id', ondelete='SET NULL', onupdate='CASCADE')
    )
    file_name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    file_path: Mapped[str] = mapped_column(
        String(500), 
        nullable=False
    )
    file_size_bytes: Mapped[int] = mapped_column(
        BigInteger, 
        nullable=False
    )
    mime_type: Mapped[str] = mapped_column(
        String(100), 
        nullable=False
    )
    duration_seconds: Mapped[Optional[DECIMAL]] = mapped_column(DECIMAL(10, 2))
    sample_rate: Mapped[Optional[int]] = mapped_column(Integer)
    channels: Mapped[Optional[int]] = mapped_column(Integer)
    bit_depth: Mapped[Optional[int]] = mapped_column(Integer)
    capture_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    gps_coordinates: Mapped[Optional[str]] = mapped_column(
        GEOGRAPHY('POINT', srid=4326, spatial_index=False)
    )
    recording_settings: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    upload_status: Mapped[str] = mapped_column(
        String(50), 
        default='pending', 
        nullable=False
    )
    processing_status: Mapped[str] = mapped_column(
        String(50), 
        default='pending', 
        nullable=False
    )
    quality_score: Mapped[Optional[DECIMAL]] = mapped_column(DECIMAL(3, 2))
    
    # Relationships
    observation: Mapped[Optional["WildlifeObservation"]] = relationship(
        "WildlifeObservation", 
        back_populates="audio"
    )
    device: Mapped[Optional["AudioSensor"]] = relationship(
        "AudioSensor", 
        back_populates="audio_recordings"
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_wildlife_audio_observation_id', 'observation_id'),
        Index('idx_wildlife_audio_device_id', 'device_id'),
        Index('idx_wildlife_audio_capture_date', 'capture_date'),
        Index('idx_wildlife_audio_gps_coordinates', 'gps_coordinates', postgresql_using='gist'),
        Index('idx_wildlife_audio_upload_status', 'upload_status'),
        Index('idx_wildlife_audio_processing_status', 'processing_status'),
        CheckConstraint('file_size_bytes > 0', name='ck_audio_file_size'),
        CheckConstraint('duration_seconds IS NULL OR duration_seconds > 0', name='ck_audio_duration'),
        CheckConstraint('sample_rate IS NULL OR sample_rate > 0', name='ck_audio_sample_rate'),
        CheckConstraint('channels IS NULL OR channels IN (1, 2)', name='ck_audio_channels'),
        CheckConstraint('bit_depth IS NULL OR bit_depth IN (8, 16, 24, 32)', name='ck_audio_bit_depth'),
        CheckConstraint(
            "upload_status IN ('pending', 'uploading', 'completed', 'failed')", 
            name='ck_audio_upload_status'
        ),
        CheckConstraint(
            "processing_status IN ('pending', 'processing', 'completed', 'failed')", 
            name='ck_audio_processing_status'
        ),
        CheckConstraint(
            'quality_score IS NULL OR quality_score BETWEEN 0 AND 1', 
            name='ck_audio_quality_score'
        ),
    )
    
    @validates('file_size_bytes')
    def validate_file_size(self, key: str, size: int) -> int:
        """Validate file size is positive."""
        if size <= 0:
            raise ValueError("File size must be positive")
        return size
    
    def __repr__(self) -> str:
        return f"<WildlifeAudio(id={self.id}, file_name={self.file_name}, upload_status={self.upload_status})>"


# =============================================================================
# Species Model
# =============================================================================

class Species(Base):
    """Species taxonomy and classification data."""
    
    __tablename__ = 'species'
    
    id: Mapped[str] = mapped_column(
        String(100), 
        primary_key=True
    )
    common_name: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    scientific_name: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        nullable=False
    )
    taxonomic_kingdom: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_phylum: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_class: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_order: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_family: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_genus: Mapped[Optional[str]] = mapped_column(String(100))
    taxonomic_species: Mapped[Optional[str]] = mapped_column(String(100))
    iucn_status: Mapped[Optional[str]] = mapped_column(String(50))
    is_endangered: Mapped[bool] = mapped_column(
        Boolean, 
        default=False, 
        nullable=False
    )
    cites_status: Mapped[Optional[str]] = mapped_column(String(50))
    native_range: Mapped[Optional[str]] = mapped_column(Text)
    habitat_preference: Mapped[Optional[str]] = mapped_column(Text)
    diet: Mapped[Optional[str]] = mapped_column(String(255))
    activity_pattern: Mapped[Optional[str]] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    # Indexes and Constraints
    __table_args__ = (
        Index('idx_species_common_name', 'common_name'),
        Index('idx_species_scientific_name', 'scientific_name'),
        Index('idx_species_taxonomic_class', 'taxonomic_class'),
        Index('idx_species_taxonomic_family', 'taxonomic_family'),
        Index('idx_species_iucn_status', 'iucn_status'),
        Index('idx_species_is_endangered', 'is_endangered'),
        Index(
            'idx_species_native_range', 
            text("to_tsvector('english', native_range)"), 
            postgresql_using='gin'
        ),
        CheckConstraint(
            "iucn_status IS NULL OR iucn_status IN ('EX', 'EW', 'CR', 'EN', 'VU', 'NT', 'LC', 'DD', 'NE')", 
            name='ck_species_iucn_status'
        ),
        CheckConstraint(
            "cites_status IS NULL OR cites_status IN ('I', 'II', 'III', 'N/A')", 
            name='ck_species_cites_status'
        ),
        CheckConstraint('is_endangered IN (true, false)', name='ck_species_is_endangered'),
    )
    
    @property
    def full_taxonomy(self) -> str:
        """Get full taxonomic classification."""
        parts = []
        if self.taxonomic_kingdom:
            parts.append(self.taxonomic_kingdom)
        if self.taxonomic_phylum:
            parts.append(self.taxonomic_phylum)
        if self.taxonomic_class:
            parts.append(self.taxonomic_class)
        if self.taxonomic_order:
            parts.append(self.taxonomic_order)
        if self.taxonomic_family:
            parts.append(self.taxonomic_family)
        if self.taxonomic_genus:
            parts.append(self.taxonomic_genus)
        if self.taxonomic_species:
            parts.append(self.taxonomic_species)
        return " > ".join(parts) if parts else "Unknown"
    
    def __repr__(self) -> str:
        return f"<Species(id={self.id}, common_name={self.common_name}, scientific_name={self.scientific_name})>"


# =============================================================================
# Audit Log Model
# =============================================================================

class AuditLog(Base):
    """System audit trail for compliance and security monitoring."""
    
    __tablename__ = 'audit_logs'
    
    id: Mapped[str] = mapped_column(
        UUID(as_uuid=True), 
        primary_key=True,
        default=uuid4
    )
    user_id: Mapped[Optional[str]] = mapped_column(
        UUID(as_uuid=True), 
        ForeignKey('users.id', ondelete='SET NULL', onupdate='CASCADE')
    )
    action: Mapped[str] = mapped_column(
        String(100), 
        nullable=False
    )
    resource_type: Mapped[str] = mapped_column(
        String(50), 
        nullable=False
    )
    resource_id: Mapped[Optional[str]] = mapped_column(String(255))
    ip_address: Mapped[Optional[str]] = mapped_column(INET)
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    request_method: Mapped[Optional[str]] = mapped_column(String(10))
    request_path: Mapped[Optional[str]] = mapped_column(String(500))
    status_code: Mapped[Optional[int]] = mapped_column(Integer)
    details: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        server_default=func.now(),
        nullable=False
    )
    
    # Relationships
    user: Mapped[Optional["User"]] = relationship(
        "User", 
        back_populates="audit_logs"
    )
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_logs_user_id', 'user_id'),
        Index('idx_audit_logs_action', 'action'),
        Index('idx_audit_logs_resource_type', 'resource_type'),
        Index('idx_audit_logs_resource_id', 'resource_id'),
        Index('idx_audit_logs_created_at', 'created_at'),
        Index('idx_audit_logs_ip_address', 'ip_address'),
        Index('idx_audit_logs_user_action', 'user_id', 'action', 'created_at'),
    )
    
    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action={self.action}, resource_type={self.resource_type})>"
