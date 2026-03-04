export type TaskStatus = 'todo' | 'in_progress' | 'in_review' | 'done'
export type Priority = 'urgent' | 'high' | 'normal' | 'low'
export type UserRole = 'admin' | 'manager' | 'member'
export type ProjectStatus = 'active' | 'paused' | 'completed' | 'archived'

export interface User {
  id: string
  name: string
  email: string
  avatar?: string
  role: UserRole
}

export interface Phase {
  id: string
  name: string
  order: number
  color: string
  project_id: string
}

export interface Task {
  id: string
  title: string
  description?: string
  status: TaskStatus
  priority: Priority
  due_date?: string
  start_date?: string
  estimated_hours?: number
  actual_hours?: number
  order: number
  phase_id?: string
  project_id: string
  creator_id: string
  assignee?: User
  created_at: string
  updated_at: string
}

export interface Project {
  id: string
  name: string
  description?: string
  status: ProjectStatus
  start_date: string
  end_date?: string
  created_at: string
  updated_at: string
}

export interface AuthToken {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}
