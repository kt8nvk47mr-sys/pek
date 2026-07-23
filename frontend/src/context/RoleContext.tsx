import { createContext, useContext, useState } from 'react'

type Role = 'zakupshchik' | 'analitik' | 'rukovoditel' | 'director'

interface RoleContextType {
  role: Role
  setRole: (role: Role) => void
}

const RoleContext = createContext<RoleContextType | null>(null)

export function RoleProvider({ children }: { children: React.ReactNode }) {
  const [role, setRole] = useState<Role>(() => {
    return (localStorage.getItem('genbi_role') as Role) || 'zakupshchik'
  })

  const handleSetRole = (newRole: Role) => {
    setRole(newRole)
    localStorage.setItem('genbi_role', newRole)
  }

  return (
    <RoleContext.Provider value={{ role, setRole: handleSetRole }}>
      {children}
    </RoleContext.Provider>
  )
}

export function useRole() {
  const ctx = useContext(RoleContext)
  if (!ctx) throw new Error('useRole must be used within RoleProvider')
  return ctx
}

export type { Role }
