# Database Architecture Document - Milestone 1
## Wildlife Population Intelligence System

**Version:** 1.0  
**Date:** July 17, 2026  
**Based on:** Software Architecture Document v1.0  

---

## Table of Contents

1. [Database Design Overview](#1-database-design-overview)
2. [Entity Relationship Diagram (ERD)](#2-entity-relationship-diagram-erd)
3. [PostgreSQL Schema Design](#3-postgresql-schema-design)
4. [MongoDB Collections](#4-mongodb-collections)
5. [Redis Design](#5-redis-design)
6. [Database Relationships](#6-database-relationships)
7. [Database Normalization](#7-database-normalization)
8. [SQLAlchemy Models](#8-sqlalchemy-models)

---

## 1. Database Design Overview

### 1.1 Polyglot Persistence Strategy

The Wildlife Population Intelligence System employs a **polyglot persistence** strategy, utilizing three distinct database technologies optimized for specific data types and access patterns.

### 1.2 Database Responsibilities

#### 1.2.1 PostgreSQL (Primary Relational Database)

**Purpose**: Store structured, transactional data requiring ACID compliance and complex relationships.

**Responsibilities**:
- User management and authentication data
- Role-based access control (RBAC) data
- Wildlife survey definitions and metadata
- Monitoring site information with geospatial data
- Camera trap and audio sensor device configurations
- Wildlife observation records
- Species taxonomy and classification data
- Audit logs for compliance and security
- Geospatial data via PostGIS extension

**Why PostgreSQL**:
- **ACID Compliance**: Ensures data integrity for critical transactional operations
- **PostGIS Extension**: Industry-standard for geospatial queries
- **Complex Relationships**: Robust foreign key support for referential integrity
- **Mature Ecosystem**: Excellent tooling, monitoring, and community support
- **JSON Support**: Native JSONB type for flexible schema evolution
- **Full-Text Search**: Built-in search capabilities

#### 1.2.2 MongoDB (Secondary Document Database)

**Purpose**: Store unstructured and semi-structured data with flexible schemas.

**Responsibilities**:
- Image upload metadata during upload process
- Audio upload metadata during upload process
- Device telemetry and sensor readings
- Processing logs and metadata

**Why MongoDB**:
- **Flexible Schema**: Accommodates varying data without schema migrations
- **Nested Documents**: Natural representation of complex nested structures
- **Horizontal Scaling**: Sharding capability for high-volume write workloads
- **Document Model**: Aligns with JSON-based data structures

#### 1.2.3 Redis (In-Memory Data Store)

**Purpose**: Store temporary, high-frequency access data requiring sub-millisecond latency.

**Responsibilities**:
- JWT token blacklist for logout and revocation
- User session data for authentication
- Rate limiting counters for API protection
- Frequently accessed dashboard statistics
- Temporary caches for species lookups, site statistics
- Celery task queue for background job processing
- Real-time notification queues

**Why Redis**:
- **Sub-millisecond Latency**: Critical for session management and rate limiting
- **Data Structures**: Rich set of data structures (Hash, List, Set, Sorted Set)
- **Pub/Sub**: Real-time messaging for notifications
- **TTL Support**: Automatic expiration for temporary data
- **Persistence Options**: RDB and AOF for durability

### 1.3 Data Flow Between Databases

**User Registration**: Application → PostgreSQL (user record) → Redis (session cache)

**Image Upload**: Application → PostgreSQL (observation record) → S3 (image storage) → MongoDB (upload metadata) → PostgreSQL (update observation)

**Authentication**: Application → Redis (session lookup) → PostgreSQL (user validation if cache miss) → Redis (rate limit check)

**Dashboard Query**: Application → Redis (cache check) → PostgreSQL (if cache miss) → Redis (populate cache)

**Background Processing**: Celery → Redis (task queue) → Celery Worker → PostgreSQL (read task data) → MongoDB (write results) → PostgreSQL (update status)

### 1.4 Milestone 1 Scope

**PostgreSQL Tables**: Users, Roles, Permissions, User Sessions, Surveys, Monitoring Sites, Camera Traps, Audio Sensors, Wildlife Observations, Wildlife Images, Wildlife Audio, Species, Audit Logs

**MongoDB Collections**: Image Upload Metadata, Audio Upload Metadata, Device Telemetry

**Redis Data Structures**: JWT blacklist, User sessions, Rate limiting, Dashboard statistics cache, Species lookup cache, Site statistics cache, Celery task queue, Real-time notifications, Distributed locks, Cache invalidation keys

---

## 2. Entity Relationship Diagram (ERD)

### 2.1 Entity List for Milestone 1

| Entity Name | Description | Primary Key |
|-------------|-------------|-------------|
| users | User accounts and authentication data | UUID |
| roles | System roles for RBAC | VARCHAR(50) |
| permissions | Granular permissions for access control | UUID |
| role_permissions | Many-to-many relationship between roles and permissions | (role_id, permission_id) |
| user_sessions | Active user sessions | UUID |
| surveys | Wildlife survey definitions | UUID |
| monitoring_sites | Geographic monitoring locations | UUID |
| camera_traps | Camera trap device configurations | UUID |
| audio_sensors | Audio sensor device configurations | UUID |
| wildlife_observations | Wildlife observation records | UUID |
| wildlife_images | Image metadata and references | UUID |
| wildlife_audio | Audio metadata and references | UUID |
| species | Species taxonomy and classification data | VARCHAR(100) |
| audit_logs | System audit trail for compliance | UUID |

### 2.2 Relationship Summary

**users → wildlife_observations**: One-to-Many (observed_by)
**users → surveys**: One-to-Many (created_by)
**users → user_sessions**: One-to-Many
**users → roles**: Many-to-One (role_id)
**roles → role_permissions**: One-to-Many
**permissions → role_permissions**: One-to-Many
**surveys → monitoring_sites**: One-to-Many
**monitoring_sites → camera_traps**: One-to-Many
**monitoring_sites → audio_sensors**: One-to-Many
**monitoring_sites → wildlife_observations**: One-to-Many
**camera_traps → wildlife_images**: One-to-Many
**audio_sensors → wildlife_audio**: One-to-Many
**wildlife_observations → wildlife_images**: One-to-One
**wildlife_observations → wildlife_audio**: One-to-One
**wildlife_observations → species**: Many-to-One
**wildlife_observations → surveys**: Many-to-One
**wildlife_observations → users**: Many-to-One (observed_by)

---

## 3. PostgreSQL Schema Design

### 3.1 users Table

**Purpose**: Store user account information for authentication and user management.

**Columns**:
- id (UUID, PK): Unique user identifier
- email (VARCHAR(255), UNIQUE, NOT NULL): User email address
- password_hash (VARCHAR(255), NOT NULL): Bcrypt hashed password
- first_name (VARCHAR(100), NOT NULL): User first name
- last_name (VARCHAR(100), NOT NULL): User last name
- role_id (VARCHAR(50), FK, NOT NULL): Reference to roles table
- organization (VARCHAR(255)): User organization/institution
- phone (VARCHAR(20)): User phone number
- is_active (BOOLEAN, DEFAULT true): Account active status
- is_verified (BOOLEAN, DEFAULT false): Email verification status
- mfa_enabled (BOOLEAN, DEFAULT false): Multi-factor auth enabled
- mfa_secret (VARCHAR(255)): MFA secret key (encrypted)
- last_login (TIMESTAMP): Last login timestamp
- failed_login_attempts (INTEGER, DEFAULT 0): Failed login attempt count
- locked_until (TIMESTAMP): Account lock expiration
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**: role_id → roles.id (ON DELETE RESTRICT ON UPDATE CASCADE)

**Indexes**: email, role_id, is_active, organization, created_at, deleted_at (partial)

### 3.2 roles Table

**Purpose**: Define system roles for Role-Based Access Control (RBAC).

**Columns**:
- id (VARCHAR(50), PK): Role identifier
- name (VARCHAR(100), UNIQUE, NOT NULL): Human-readable role name
- description (TEXT): Role description
- is_system (BOOLEAN, DEFAULT false): System role flag (cannot delete)
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp

**Indexes**: name, is_system

### 3.3 permissions Table

**Purpose**: Define granular permissions for access control.

**Columns**:
- id (UUID, PK): Unique permission identifier
- name (VARCHAR(100), UNIQUE, NOT NULL): Permission name (e.g., 'surveys.create')
- resource (VARCHAR(50), NOT NULL): Resource type (e.g., 'surveys', 'users')
- action (VARCHAR(50), NOT NULL): Action type (e.g., 'create', 'read', 'update', 'delete')
- description (TEXT): Permission description
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp

**Indexes**: name, resource, action, resource_action

### 3.4 role_permissions Table

**Purpose**: Many-to-many relationship between roles and permissions.

**Columns**:
- role_id (VARCHAR(50), FK, PK): Reference to roles table
- permission_id (UUID, FK, PK): Reference to permissions table
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp

**Primary Key**: (role_id, permission_id) composite

**Foreign Keys**: 
- role_id → roles.id (ON DELETE CASCADE ON UPDATE CASCADE)
- permission_id → permissions.id (ON DELETE CASCADE ON UPDATE CASCADE)

**Indexes**: permission_id

### 3.5 user_sessions Table

**Purpose**: Store active user session data for authentication and session management.

**Columns**:
- id (UUID, PK): Unique session identifier
- user_id (UUID, FK, NOT NULL): Reference to users table
- token_hash (VARCHAR(255), UNIQUE, NOT NULL): Hashed JWT token for blacklist
- ip_address (INET): Client IP address
- user_agent (TEXT): Client user agent string
- device_info (JSONB): Device information (browser, OS)
- expires_at (TIMESTAMP, NOT NULL): Session expiration timestamp
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp

**Foreign Keys**: user_id → users.id (ON DELETE CASCADE ON UPDATE CASCADE)

**Indexes**: user_id, token_hash, expires_at, created_at

### 3.6 surveys Table

**Purpose**: Store wildlife survey definitions and metadata.

**Columns**:
- id (UUID, PK): Unique survey identifier
- name (VARCHAR(255), NOT NULL): Survey name
- description (TEXT): Survey description
- created_by (UUID, FK): User who created the survey
- start_date (DATE, NOT NULL): Survey start date
- end_date (DATE): Survey end date
- status (VARCHAR(50), DEFAULT 'active', NOT NULL): Survey status
- objective (TEXT): Survey objective
- methodology (TEXT): Survey methodology
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**: created_by → users.id (ON DELETE SET NULL ON UPDATE CASCADE)

**Indexes**: created_by, status, dates, name, deleted_at (partial)

**Check Constraints**: status IN ('active', 'completed', 'archived', 'paused'), end_date >= start_date

### 3.7 monitoring_sites Table

**Purpose**: Store geographic monitoring site information with geospatial data.

**Columns**:
- id (UUID, PK): Unique site identifier
- survey_id (UUID, FK, NOT NULL): Reference to surveys table
- name (VARCHAR(255), NOT NULL): Site name
- description (TEXT): Site description
- location (GEOGRAPHY(POINT, 4326), NOT NULL): GPS coordinates (PostGIS)
- habitat_type (VARCHAR(100)): Habitat classification
- protected_area (VARCHAR(255)): Protected area name
- elevation_meters (INTEGER): Elevation in meters
- area_size_hectares (DECIMAL(10,2)): Area size in hectares
- climate_zone (VARCHAR(50)): Climate zone classification
- accessibility (VARCHAR(50)): Accessibility level
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**: survey_id → surveys.id (ON DELETE CASCADE ON UPDATE CASCADE)

**Indexes**: survey_id, location (GIST), habitat_type, protected_area, deleted_at (partial)

**Check Constraints**: elevation_meters >= 0, area_size_hectares > 0

### 3.8 camera_traps Table

**Purpose**: Store camera trap device configurations and metadata.

**Columns**:
- id (UUID, PK): Unique device identifier
- site_id (UUID, FK, NOT NULL): Reference to monitoring_sites table
- device_name (VARCHAR(255), NOT NULL): Device name
- serial_number (VARCHAR(100), UNIQUE): Device serial number
- manufacturer (VARCHAR(100)): Device manufacturer
- model (VARCHAR(100)): Device model
- installation_date (DATE): Installation date
- status (VARCHAR(50), DEFAULT 'active', NOT NULL): Device status
- last_maintenance (DATE): Last maintenance date
- next_maintenance (DATE): Next scheduled maintenance
- configuration (JSONB): Device configuration (settings, intervals)
- location_offset (GEOGRAPHY(POINT, 4326)): Precise device location
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**: site_id → monitoring_sites.id (ON DELETE RESTRICT ON UPDATE CASCADE)

**Indexes**: site_id, serial_number, status, location_offset (GIST), deleted_at (partial)

**Check Constraints**: status IN ('active', 'inactive', 'maintenance', 'retired', 'malfunction')

### 3.9 audio_sensors Table

**Purpose**: Store audio sensor device configurations and metadata.

**Columns**:
- id (UUID, PK): Unique device identifier
- site_id (UUID, FK, NOT NULL): Reference to monitoring_sites table
- device_name (VARCHAR(255), NOT NULL): Device name
- serial_number (VARCHAR(100), UNIQUE): Device serial number
- manufacturer (VARCHAR(100)): Device manufacturer
- model (VARCHAR(100)): Device model
- installation_date (DATE): Installation date
- status (VARCHAR(50), DEFAULT 'active', NOT NULL): Device status
- last_maintenance (DATE): Last maintenance date
- next_maintenance (DATE): Next scheduled maintenance
- configuration (JSONB): Device configuration (sample rate, gain, etc.)
- location_offset (GEOGRAPHY(POINT, 4326)): Precise device location
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**: site_id → monitoring_sites.id (ON DELETE RESTRICT ON UPDATE CASCADE)

**Indexes**: site_id, serial_number, status, location_offset (GIST), deleted_at (partial)

**Check Constraints**: status IN ('active', 'inactive', 'maintenance', 'retired', 'malfunction')

### 3.10 wildlife_observations Table

**Purpose**: Store wildlife observation records linking to surveys, sites, and species.

**Columns**:
- id (UUID, PK): Unique observation identifier
- survey_id (UUID, FK, NOT NULL): Reference to surveys table
- site_id (UUID, FK, NOT NULL): Reference to monitoring_sites table
- observed_by (UUID, FK, NOT NULL): User who made the observation
- observation_date (TIMESTAMP, NOT NULL): Date and time of observation
- observation_type (VARCHAR(50), NOT NULL): Type of observation
- species_id (VARCHAR(100), FK): Reference to species table
- count (INTEGER, DEFAULT 1, NOT NULL): Number of individuals observed
- confidence (DECIMAL(5,4)): Identification confidence (0-1)
- sex (VARCHAR(20)): Sex of observed animal
- age_class (VARCHAR(50)): Age class (juvenile, adult, etc.)
- behavior (VARCHAR(100)): Observed behavior
- weather_conditions (VARCHAR(100)): Weather during observation
- notes (TEXT): Additional notes
- verified (BOOLEAN, DEFAULT false, NOT NULL): Expert verification status
- verified_by (UUID, FK): User who verified the observation
- verified_at (TIMESTAMP): Verification timestamp
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**:
- survey_id → surveys.id (ON DELETE RESTRICT ON UPDATE CASCADE)
- site_id → monitoring_sites.id (ON DELETE RESTRICT ON UPDATE CASCADE)
- observed_by → users.id (ON DELETE RESTRICT ON UPDATE CASCADE)
- species_id → species.id (ON DELETE RESTRICT ON UPDATE CASCADE)
- verified_by → users.id (ON DELETE SET NULL ON UPDATE CASCADE)

**Indexes**: survey_id, site_id, observed_by, species_id, observation_date, observation_type, verified, deleted_at (partial), survey_site_date

**Check Constraints**: observation_type IN ('visual', 'image', 'audio', 'camera_trap', 'drone'), count > 0, confidence BETWEEN 0 AND 1, sex IN ('male', 'female', 'unknown', 'hermaphrodite')

### 3.11 wildlife_images Table

**Purpose**: Store wildlife image metadata and references to storage.

**Columns**:
- id (UUID, PK): Unique image identifier
- observation_id (UUID, FK, UNIQUE): Reference to wildlife_observations table
- device_id (UUID, FK): Reference to camera_traps table
- file_name (VARCHAR(255), NOT NULL): Original file name
- file_path (VARCHAR(500), NOT NULL): S3 storage path
- file_size_bytes (BIGINT, NOT NULL): File size in bytes
- mime_type (VARCHAR(100), NOT NULL): MIME type (e.g., image/jpeg)
- width (INTEGER): Image width in pixels
- height (INTEGER): Image height in pixels
- capture_date (TIMESTAMP): Original capture timestamp
- gps_coordinates (GEOGRAPHY(POINT, 4326)): GPS coordinates from EXIF
- camera_settings (JSONB): Camera settings (ISO, aperture, etc.)
- exif_data (JSONB): Full EXIF data
- upload_status (VARCHAR(50), DEFAULT 'pending', NOT NULL): Upload/processing status
- processing_status (VARCHAR(50), DEFAULT 'pending', NOT NULL): AI processing status
- quality_score (DECIMAL(3,2)): Image quality score
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**:
- observation_id → wildlife_observations.id (ON DELETE CASCADE ON UPDATE CASCADE)
- device_id → camera_traps.id (ON DELETE SET NULL ON UPDATE CASCADE)

**Indexes**: observation_id, device_id, capture_date, gps_coordinates (GIST), upload_status, processing_status, deleted_at (partial)

**Check Constraints**: file_size_bytes > 0, width > 0, height > 0, upload_status IN ('pending', 'uploading', 'completed', 'failed'), processing_status IN ('pending', 'processing', 'completed', 'failed'), quality_score BETWEEN 0 AND 1

### 3.12 wildlife_audio Table

**Purpose**: Store wildlife audio recording metadata and references to storage.

**Columns**:
- id (UUID, PK): Unique audio identifier
- observation_id (UUID, FK, UNIQUE): Reference to wildlife_observations table
- device_id (UUID, FK): Reference to audio_sensors table
- file_name (VARCHAR(255), NOT NULL): Original file name
- file_path (VARCHAR(500), NOT NULL): S3 storage path
- file_size_bytes (BIGINT, NOT NULL): File size in bytes
- mime_type (VARCHAR(100), NOT NULL): MIME type (e.g., audio/wav)
- duration_seconds (DECIMAL(10,2)): Recording duration in seconds
- sample_rate (INTEGER): Sample rate in Hz
- channels (INTEGER): Number of audio channels
- bit_depth (INTEGER): Bit depth
- capture_date (TIMESTAMP): Original capture timestamp
- gps_coordinates (GEOGRAPHY(POINT, 4326)): GPS coordinates from device
- recording_settings (JSONB): Recording settings (gain, filter, etc.)
- upload_status (VARCHAR(50), DEFAULT 'pending', NOT NULL): Upload/processing status
- processing_status (VARCHAR(50), DEFAULT 'pending', NOT NULL): AI processing status
- quality_score (DECIMAL(3,2)): Audio quality score
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp
- deleted_at (TIMESTAMP): Soft delete timestamp

**Foreign Keys**:
- observation_id → wildlife_observations.id (ON DELETE CASCADE ON UPDATE CASCADE)
- device_id → audio_sensors.id (ON DELETE SET NULL ON UPDATE CASCADE)

**Indexes**: observation_id, device_id, capture_date, gps_coordinates (GIST), upload_status, processing_status, deleted_at (partial)

**Check Constraints**: file_size_bytes > 0, duration_seconds > 0, sample_rate > 0, channels IN (1, 2), bit_depth IN (8, 16, 24, 32), upload_status IN ('pending', 'uploading', 'completed', 'failed'), processing_status IN ('pending', 'processing', 'completed', 'failed'), quality_score BETWEEN 0 AND 1

### 3.13 species Table

**Purpose**: Store species taxonomy and classification data.

**Columns**:
- id (VARCHAR(100), PK): Species identifier (e.g., scientific name)
- common_name (VARCHAR(255), NOT NULL): Common species name
- scientific_name (VARCHAR(255), UNIQUE, NOT NULL): Scientific name (binomial)
- taxonomic_kingdom (VARCHAR(100)): Taxonomic kingdom
- taxonomic_phylum (VARCHAR(100)): Taxonomic phylum
- taxonomic_class (VARCHAR(100)): Taxonomic class
- taxonomic_order (VARCHAR(100)): Taxonomic order
- taxonomic_family (VARCHAR(100)): Taxonomic family
- taxonomic_genus (VARCHAR(100)): Taxonomic genus
- taxonomic_species (VARCHAR(100)): Taxonomic species
- iucn_status (VARCHAR(50)): IUCN conservation status
- is_endangered (BOOLEAN, DEFAULT false, NOT NULL): Endangered species flag
- cites_status (VARCHAR(50)): CITES protection status
- native_range (TEXT): Geographic native range
- habitat_preference (TEXT): Preferred habitat types
- diet (VARCHAR(255)): Diet classification
- activity_pattern (VARCHAR(50)): Activity pattern (diurnal, nocturnal, etc.)
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp
- updated_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record update timestamp

**Indexes**: common_name, scientific_name, taxonomic_class, taxonomic_family, iucn_status, is_endangered, native_range (GIN full-text)

**Check Constraints**: iucn_status IN ('EX', 'EW', 'CR', 'EN', 'VU', 'NT', 'LC', 'DD', 'NE'), cites_status IN ('I', 'II', 'III', 'N/A')

### 3.14 audit_logs Table

**Purpose**: Store system audit trail for compliance and security monitoring.

**Columns**:
- id (UUID, PK): Unique log entry identifier
- user_id (UUID, FK): User who performed the action
- action (VARCHAR(100), NOT NULL): Action performed (e.g., 'user.create', 'survey.delete')
- resource_type (VARCHAR(50), NOT NULL): Type of resource affected
- resource_id (VARCHAR(255)): ID of affected resource
- ip_address (INET): Client IP address
- user_agent (TEXT): Client user agent string
- request_method (VARCHAR(10)): HTTP method (GET, POST, etc.)
- request_path (VARCHAR(500)): API endpoint path
- status_code (INTEGER): HTTP status code
- details (JSONB): Additional action details
- error_message (TEXT): Error message if action failed
- created_at (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP): Record creation timestamp

**Foreign Keys**: user_id → users.id (ON DELETE SET NULL ON UPDATE CASCADE)

**Indexes**: user_id, action, resource_type, resource_id, created_at, ip_address, user_action

---

## 4. MongoDB Collections

### 4.1 image_upload_metadata Collection

**Purpose**: Store temporary metadata during image upload process before AI analysis.

**Document Structure**:
```javascript
{
  "_id": ObjectId,
  "upload_id": UUID,
  "observation_id": UUID,
  "user_id": UUID,
  "file_name": String,
  "file_size_bytes": Number,
  "mime_type": String,
  "upload_status": String, // 'pending', 'uploading', 'completed', 'failed'
  "upload_progress": Number, // 0-100
  "chunks": [
    {
      "chunk_number": Number,
      "chunk_size": Number,
      "uploaded_at": Date,
      "etag": String
    }
  ],
  "s3_path": String,
  "error_message": String,
  "created_at": Date,
  "updated_at": Date,
  "completed_at": Date
}
```

**Indexes**: upload_id (unique), user_id, observation_id, upload_status, created_at, upload_status_created_at

**TTL**: 24 hours for completed/failed uploads

### 4.2 audio_upload_metadata Collection

**Purpose**: Store temporary metadata during audio upload process before AI analysis.

**Document Structure**:
```javascript
{
  "_id": ObjectId,
  "upload_id": UUID,
  "observation_id": UUID,
  "user_id": UUID,
  "file_name": String,
  "file_size_bytes": Number,
  "mime_type": String,
  "duration_seconds": Number,
  "sample_rate": Number,
  "channels": Number,
  "upload_status": String,
  "upload_progress": Number,
  "chunks": [...],
  "s3_path": String,
  "error_message": String,
  "created_at": Date,
  "updated_at": Date,
  "completed_at": Date
}
```

**Indexes**: upload_id (unique), user_id, observation_id, upload_status, created_at, upload_status_created_at

**TTL**: 24 hours for completed/failed uploads

### 4.3 device_telemetry Collection

**Purpose**: Store device telemetry and sensor readings from camera traps and audio sensors.

**Document Structure**:
```javascript
{
  "_id": ObjectId,
  "device_id": UUID,
  "device_type": String, // 'camera_trap' or 'audio_sensor'
  "timestamp": Date,
  "battery_level": Number, // 0-100
  "memory_usage": Number, // 0-100
  "storage_usage": Number, // 0-100
  "signal_strength": Number, // dBm
  "temperature": Number, // Celsius
  "humidity": Number, // Percentage
  "last_heartbeat": Date,
  "status": String, // 'online', 'offline', 'error'
  "error_codes": [String],
  "firmware_version": String,
  "location": {
    "type": "Point",
    "coordinates": [longitude, latitude]
  },
  "custom_metrics": {},
  "created_at": Date
}
```

**Indexes**: device_id_timestamp, device_type_timestamp, status_timestamp, timestamp, location (2dsphere)

**TTL**: 90 days

---

## 5. Redis Design

### 5.1 JWT Blacklist

**Key Pattern**: `jwt:blacklist:{token_jti}`

**Data Type**: String

**Value**: Token expiration timestamp (Unix timestamp)

**TTL**: Token remaining lifetime

### 5.2 User Sessions

**Key Pattern**: `session:{session_id}`

**Data Type**: Hash

**Fields**: user_id, role, ip_address, user_agent, created_at, expires_at, last_activity

**TTL**: 24 hours

### 5.3 Rate Limiting

**Key Pattern**: `ratelimit:{user_id}:{endpoint}`

**Data Type**: String (counter)

**Value**: Request count in current window

**TTL**: 60 seconds

### 5.4 Dashboard Statistics Cache

**Key Patterns**:
- `dashboard:user:{user_id}` - User-specific dashboard data (TTL: 5 minutes)
- `stats:site:{site_id}` - Monitoring site statistics (TTL: 15 minutes)
- `stats:survey:{survey_id}` - Survey statistics (TTL: 15 minutes)
- `stats:global:*` - Global statistics (TTL: 1 hour)

**Data Type**: String (JSON)

### 5.5 Species Lookup Cache

**Key Pattern**: `species:{species_id}`

**Data Type**: String (JSON)

**TTL**: 1 hour

### 5.6 Site Statistics Cache

**Key Pattern**: `stats:site:{site_id}`

**Data Type**: String (JSON)

**TTL**: 15 minutes

### 5.7 Celery Task Queue

**Key Patterns**:
- `celery` - Default task queue
- `celery:high_priority` - High priority tasks
- `celery:image_processing` - Image processing tasks
- `celery:audio_processing` - Audio processing tasks
- `celery-task-meta-{task_id}` - Task result storage

**Data Type**: List (queues), Hash (results)

**TTL**: Task results: 24 hours

### 5.8 Real-time Notifications

**Key Pattern**: `notifications:{user_id}`

**Data Type**: List

**Value**: Notification objects (JSON strings)

**TTL**: 7 days

### 5.9 Distributed Locks

**Key Pattern**: `lock:{resource_name}`

**Data Type**: String

**Value**: Lock holder identifier (worker ID)

**TTL**: Lock timeout (prevents deadlocks)

### 5.10 Cache Invalidation Keys

**Key Pattern**: `cache_keys:{resource_type}:{resource_id}`

**Data Type**: Set

**Value**: Cache key names

**TTL**: None (manual management)

---

## 6. Database Relationships

### 6.1 Cascade Delete Rules

- **users.role_id → roles**: RESTRICT (cannot delete role with assigned users)
- **surveys.created_by → users**: SET NULL (survey can exist without creator)
- **monitoring_sites.survey_id → surveys**: CASCADE (sites belong to survey)
- **camera_traps.site_id → monitoring_sites**: RESTRICT (cannot delete site with active devices)
- **audio_sensors.site_id → monitoring_sites**: RESTRICT (cannot delete site with active devices)
- **wildlife_observations.survey_id → surveys**: RESTRICT (cannot delete survey with observations)
- **wildlife_observations.site_id → monitoring_sites**: RESTRICT (cannot delete site with observations)
- **wildlife_observations.observed_by → users**: RESTRICT (cannot delete user with observations)
- **wildlife_observations.species_id → species**: RESTRICT (cannot delete species with observations)
- **wildlife_observations.verified_by → users**: SET NULL (observation can exist without verifier)
- **wildlife_images.observation_id → wildlife_observations**: CASCADE (images depend on observation)
- **wildlife_images.device_id → camera_traps**: SET NULL (image can exist without device)
- **wildlife_audio.observation_id → wildlife_observations**: CASCADE (audio depends on observation)
- **wildlife_audio.device_id → audio_sensors**: SET NULL (audio can exist without device)
- **user_sessions.user_id → users**: CASCADE (sessions deleted with user)
- **role_permissions.role_id → roles**: CASCADE (role permissions deleted with role)
- **role_permissions.permission_id → permissions**: CASCADE (role permissions deleted with permission)
- **audit_logs.user_id → users**: SET NULL (log can exist without user)

### 6.2 Cascade Update Rules

All foreign keys use **ON UPDATE CASCADE** for the referenced primary key.

### 6.3 Referential Integrity

- Database-level foreign key constraints enforce basic referential integrity
- Application-level validation for complex business rules
- Transaction management for multi-table operations
- Soft delete preserves data relationships

### 6.4 Foreign Key Strategy

- Naming convention: `{table_name}_{referenced_column}`
- All foreign keys are indexed for join performance
- Nullable strategy reflects business requirements
- UUID primary keys for distributed system compatibility

### 6.5 Data Consistency Approach

- Transaction boundaries for create/update/delete operations
- Optimistic locking via updated_at timestamp
- Eventual consistency for MongoDB and Redis
- Multi-layer validation (database, application, business logic)

---

## 7. Database Normalization

### 7.1 First Normal Form (1NF) Compliance

- All columns contain atomic values
- All tables have primary keys
- All column names are unique within each table
- JSONB columns treated as single values for flexible data

### 7.2 Second Normal Form (2NF) Compliance

- Single-column primary keys for most tables
- Composite primary key for role_permissions (role_id, permission_id)
- No partial dependencies in any table
- All non-key attributes fully depend on entire primary key

### 7.3 Third Normal Form (3NF) Compliance

- No transitive dependencies
- No derived attributes stored (except timestamps)
- Reference data separated into lookup tables (roles, species, permissions)
- All non-key attributes depend only on primary key

### 7.4 Normalization Decisions

- **Separation of Roles and Permissions**: Flexibility, reusability, maintainability
- **Separation of Species Data**: Data integrity, consistency, rich metadata
- **Separation of Devices from Sites**: Cardinality, device lifecycle, rich metadata
- **Separation of Images and Audio from Observations**: Cardinality, rich metadata, storage reference
- **JSONB for Flexible Data**: Flexibility, performance, extensibility
- **Soft Delete Pattern**: Audit trail, recovery, analytics
- **Geospatial Data in PostgreSQL**: Integration, performance, consistency

---

## 8. SQLAlchemy Models

Due to the length of the complete SQLAlchemy models, they will be provided in a separate file: `backend/app/db/models.py`

The models include:
- Base class and mixins (TimestampMixin, SoftDeleteMixin)
- User and authentication models (Role, Permission, RolePermission, User, UserSession)
- Survey and monitoring site models (Survey, MonitoringSite)
- Device models (CameraTrap, AudioSensor)
- Observation and media models (WildlifeObservation, WildlifeImage, WildlifeAudio)
- Species model (Species)
- Audit log model (AuditLog)

All models include:
- Proper relationships with back_populates
- Indexes for performance
- Check constraints for data validation
- Hybrid properties for computed fields
- Validation methods
- Repr methods for debugging
- Type annotations for IDE support

---

**Document End**
