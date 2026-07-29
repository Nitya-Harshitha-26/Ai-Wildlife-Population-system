export const API_ENDPOINTS = {
  // Health
  HEALTH: '/api/v1/health/',
  HEALTH_READINESS: '/api/v1/health/readiness',
  HEALTH_LIVENESS: '/api/v1/health/liveness',

  // Authentication (future)
  LOGIN: '/api/v1/auth/login',
  REGISTER: '/api/v1/auth/register',
  LOGOUT: '/api/v1/auth/logout',
  REFRESH_TOKEN: '/api/v1/auth/refresh',
  FORGOT_PASSWORD: '/api/v1/auth/forgot-password',
  RESET_PASSWORD: '/api/v1/auth/reset-password',

  // Surveys (future)
  SURVEYS: '/api/v1/surveys',
  SURVEY_DETAILS: (id: string) => `/api/v1/surveys/${id}`,

  // Monitoring Sites (future)
  SITES: '/api/v1/sites',
  SITE_DETAILS: (id: string) => `/api/v1/sites/${id}`,

  // Devices (future)
  CAMERA_TRAPS: '/api/v1/devices/camera-traps',
  AUDIO_SENSORS: '/api/v1/devices/audio-sensors',

  // Observations (future)
  OBSERVATIONS: '/api/v1/observations',
  OBSERVATION_DETAILS: (id: string) => `/api/v1/observations/${id}`,

  // Media (future)
  IMAGES: '/api/v1/media/images',
  AUDIO: '/api/v1/media/audio',

  // Notifications (future)
  NOTIFICATIONS: '/api/v1/notifications',

  // Settings (future)
  PROFILE: '/api/v1/settings/profile',
  PREFERENCES: '/api/v1/settings/preferences',
} as const
