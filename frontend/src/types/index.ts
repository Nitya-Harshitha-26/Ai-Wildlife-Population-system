export interface ApiResponse<T> {
  data: T
  message?: string
}

export interface ApiError {
  error_code: string
  message: string
  details?: Record<string, any>
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  role: string
  organization?: string
  is_active: boolean
}

export interface NavigationItem {
  name: string
  href: string
  icon: any
  badge?: number
}
