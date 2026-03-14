export interface User {
  id: string
  username: string
  email: string | null
  nom: string
  role: 'admin' | 'user'
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export interface UserCreatePayload {
  username: string
  password: string
  email?: string | null
  nom: string
  role: 'admin' | 'user'
  is_active: boolean
}

export interface UserUpdatePayload {
  username?: string
  password?: string
  email?: string | null
  nom?: string
  role?: 'admin' | 'user'
  is_active?: boolean
}

