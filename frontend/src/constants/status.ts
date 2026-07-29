export const SURVEY_STATUS = {
  ACTIVE: 'active',
  COMPLETED: 'completed',
  ARCHIVED: 'archived',
  PAUSED: 'paused',
} as const

export const DEVICE_STATUS = {
  ACTIVE: 'active',
  INACTIVE: 'inactive',
  MAINTENANCE: 'maintenance',
  RETIRED: 'retired',
  MALFUNCTION: 'malfunction',
} as const

export const OBSERVATION_TYPE = {
  VISUAL: 'visual',
  IMAGE: 'image',
  AUDIO: 'audio',
  CAMERA_TRAP: 'camera_trap',
  DRONE: 'drone',
} as const

export const UPLOAD_STATUS = {
  PENDING: 'pending',
  UPLOADING: 'uploading',
  COMPLETED: 'completed',
  FAILED: 'failed',
} as const

export const PROCESSING_STATUS = {
  PENDING: 'pending',
  PROCESSING: 'processing',
  COMPLETED: 'completed',
  FAILED: 'failed',
} as const

export const IUCN_STATUS = {
  EX: 'EX',
  EW: 'EW',
  CR: 'CR',
  EN: 'EN',
  VU: 'VU',
  NT: 'NT',
  LC: 'LC',
  DD: 'DD',
  NE: 'NE',
} as const
