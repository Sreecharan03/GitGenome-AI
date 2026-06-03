import { createContext, useContext, useState, useEffect } from 'react'
import type { ReactNode } from 'react'
import axios from 'axios'

interface UserContextValue {
  currentUser: string
  setCurrentUser: (u: string) => void
  users: string[]
  refreshUsers: () => void
}

const UserContext = createContext<UserContextValue>({
  currentUser: '',
  setCurrentUser: () => {},
  users: [],
  refreshUsers: () => {},
})

const LS_KEY = 'gitgenome_current_user'

export function UserProvider({ children }: { children: ReactNode }) {
  const [currentUser, setCurrentUserState] = useState<string>(
    () => localStorage.getItem(LS_KEY) ?? ''
  )
  const [users, setUsers] = useState<string[]>([])

  const refreshUsers = () => {
    axios.get('/api/v1/users').then(r => {
      const list: string[] = r.data.users ?? []
      setUsers(list)
      // Auto-select first user if none selected
      if (!currentUser && list.length > 0) {
        setCurrentUserState(list[0])
        localStorage.setItem(LS_KEY, list[0])
      }
    }).catch(() => {})
  }

  useEffect(() => { refreshUsers() }, [])

  const setCurrentUser = (u: string) => {
    setCurrentUserState(u)
    localStorage.setItem(LS_KEY, u)
  }

  return (
    <UserContext.Provider value={{ currentUser, setCurrentUser, users, refreshUsers }}>
      {children}
    </UserContext.Provider>
  )
}

export const useUser = () => useContext(UserContext)
