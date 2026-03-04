import axios, { AxiosInstance } from 'axios'
import { AuthToken, Task, TaskStatus, Priority } from '@types'

class APIClient {
  private client: AxiosInstance
  private token: string | null = localStorage.getItem('access_token')

  constructor() {
    this.client = axios.create({
      baseURL: '/api',
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Add token to every request
    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('access_token')
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    })
  }

  // Auth
  async register(name: string, email: string, password: string) {
    const response = await this.client.post('/auth/register', { name, email, password })
    return response.data
  }

  async login(email: string, password: string): Promise<AuthToken> {
    const response = await this.client.post('/auth/login', { email, password })
    const { access_token } = response.data
    localStorage.setItem('access_token', access_token)
    return response.data
  }

  async getMe() {
    const response = await this.client.get('/auth/me')
    return response.data
  }

  async logout() {
    localStorage.removeItem('access_token')
  }

  // Tasks
  async listTasks(projectId: string, params?: {
    status?: TaskStatus
    priority?: Priority
    assignee_id?: string
    phase_id?: string
    search?: string
    page?: number
    limit?: number
  }) {
    const response = await this.client.get('/tasks', {
      params: { project_id: projectId, ...params }
    })
    return response.data
  }

  async createTask(data: any) {
    const response = await this.client.post('/tasks', data)
    return response.data
  }

  async getTask(taskId: string) {
    const response = await this.client.get(`/tasks/${taskId}`)
    return response.data
  }

  async updateTask(taskId: string, data: any) {
    const response = await this.client.put(`/tasks/${taskId}`, data)
    return response.data
  }

  async deleteTask(taskId: string) {
    await this.client.delete(`/tasks/${taskId}`)
  }

  async moveTask(taskId: string, phaseId: string, order: number) {
    const response = await this.client.patch(`/tasks/${taskId}/move`, {
      phase_id: phaseId,
      order,
    })
    return response.data
  }

  async getOverdueTasks(projectId: string) {
    const response = await this.client.get('/tasks/overdue', {
      params: { project_id: projectId }
    })
    return response.data
  }
}

export const apiClient = new APIClient()
