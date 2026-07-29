export const ROLES = {
  RESEARCHER: 'researcher',
  CONSERVATION_OFFICER: 'conservation_officer',
  FOREST_OFFICER: 'forest_officer',
  ADMIN: 'admin',
} as const

export type Role = typeof ROLES[keyof typeof ROLES]

export const ROLE_HIERARCHY: Record<Role, number> = {
  [ROLES.RESEARCHER]: 1,
  [ROLES.CONSERVATION_OFFICER]: 2,
  [ROLES.FOREST_OFFICER]: 2,
  [ROLES.ADMIN]: 3,
}

export const ROLE_LABELS: Record<Role, string> = {
  [ROLES.RESEARCHER]: 'Wildlife Researcher',
  [ROLES.CONSERVATION_OFFICER]: 'Conservation Officer',
  [ROLES.FOREST_OFFICER]: 'Forest Department Officer',
  [ROLES.ADMIN]: 'Administrator',
}
