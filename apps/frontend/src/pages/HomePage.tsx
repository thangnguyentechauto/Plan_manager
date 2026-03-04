import React from 'react'
import { useAuthStore } from '@stores/authStore'

export const HomePage: React.FC = () => {
  const { user, logout } = useAuthStore()

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold">Workflow Manager</h1>
          {user && (
            <div className="mt-4 flex items-center gap-4">
              <span>Welcome, {user.name}</span>
              <button
                onClick={logout}
                className="text-red-600 hover:text-red-700"
              >
                Logout
              </button>
            </div>
          )}
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 py-12">
        <p className="text-gray-600">Select a project to begin</p>
      </main>
    </div>
  )
}
