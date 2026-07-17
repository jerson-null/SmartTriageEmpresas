import { createContext, useContext, useState } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(sessionStorage.getItem('hd_user')) } catch { return null }
  })

  const signIn = (userData) => {
    setUser(userData)
    sessionStorage.setItem('hd_user', JSON.stringify(userData))
  }

  const signOut = () => {
    setUser(null)
    sessionStorage.removeItem('hd_user')
  }

  return (
    <AuthContext.Provider value={{ user, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
