"""
Status constants for various entities.
"""

from enum import Enum


class SurveyStatus(str, Enum):
    """Survey status."""
    
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    PAUSED = "paused"


class DeviceStatus(str, Enum):
    """Device status."""
    
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    RETIRED = "retired"
    MALFUNCTION = "malfunction"


class ObservationType(str, Enum):
    """Observation type."""
    
    VISUAL = "visual"
    IMAGE = "image"
    AUDIO = "audio"
    CAMERA_TRAP = "camera_trap"
    DRONE = "drone"


class UploadStatus(str, Enum):
    """Upload status."""
    
    PENDING = "pending"
    UPLOADING = "uploading"
    COMPLETED = "completed"
    FAILED = "failed"


class ProcessingStatus(str, Enum):
    """Processing status."""
    
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class IUCNStatus(str, Enum):
    """IUCN conservation status."""
    
    EX = "EX"  # Extinct
    EW = "EW"  # Extinct in the Wild
    CR = "CR"  # Critically Endangered
    EN = "EN"  # Endangered
    VU = "VU"  # Vulnerable
    NT = "NT"  # Near Threatened
    LC = "LC"  # Least Concern
    DD = "DD"  # Data Deficient
    NE = "NE"  # Not Evaluated
