import type { UserRole } from '../types'

type RoleSwitcherProps = {
  role: UserRole
  onChange: (role: UserRole) => void
}

export function RoleSwitcher({ role, onChange }: RoleSwitcherProps) {
  return (
    <div className="role-switcher" aria-label="Local demo role">
      {(['admin', 'user'] as const).map((option) => (
        <button
          className={role === option ? 'active' : ''}
          key={option}
          onClick={() => onChange(option)}
          type="button"
        >
          {option === 'admin' ? 'Admin' : 'Read only'}
        </button>
      ))}
    </div>
  )
}
