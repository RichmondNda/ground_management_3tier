export interface ApiFieldError {
  field: string
  message: string
}

export interface ApiError {
  type: string
  title: string
  status: number
  detail?: string
  instance?: string
  errors?: ApiFieldError[]
}

