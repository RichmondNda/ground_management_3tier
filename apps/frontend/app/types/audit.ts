export interface AuditLogEntry {
  id: string
  user_id: string | null
  created_at: string
  action: string
  entity_type: string
  entity_id: string | null
  summary: string
  details: Record<string, unknown> | null
  user_username: string | null
}

export interface AuditLogListResponse {
  data: AuditLogEntry[]
  meta: {
    page: number
    size: number
    total: number
    pages: number
  }
}
