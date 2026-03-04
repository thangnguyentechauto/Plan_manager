import { create } from 'zustand'
import { User } from '@types'
import { apiClient } from '@services/api'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  register: (name: string, email: string, password: string) => Promise<void>
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  fetchUser: () => Promise<void>
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: !!localStorage.getItem('access_token'),
  isLoading: false,

  register: async (name: string, email: string, password: string) => {
    set({ isLoading: true })
    try {
      await apiClient.register(name, email, password)
      set({ isLoading: false })
    } catch (error) {
      set({ isLoading: false })
      throw error
    }
  },

  login: async (email: string, password: string) => {
    set({ isLoading: true })
    try {
      await apiClient.login(email, password)
      const user = await apiClient.getMe()
      set({ user, isAuthenticated: true, isLoading: false })
    } catch (error) {
      set({ isLoading: false })
      throw error
    }
  },

  logout: () => {
    apiClient.logout()
    set({ user: null, isAuthenticated: false })
  },

  fetchUser: async () => {
    set({ isLoading: true })
    try {
      const user = await apiClient.getMe()
      set({ user, isAuthenticated: true, isLoading: false })
    } catch (error) {
      set({ isLoading: false })
    }
  },
}))
