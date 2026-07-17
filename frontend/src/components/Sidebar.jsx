import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export function Sidebar() {
  const { user, signOut } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => { signOut(); navigate('/') }
  const initials = user ? (user.nombre?.[0] ?? user.nickName?.[0] ?? '?').toUpperCase() : '?'

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">🔺</div>
        <div>
          <div className="sidebar-logo-text">SmartTriage TI</div>
          <div className="sidebar-logo-sub">Mesa de Ayuda</div>
        </div>
      </div>

      <div className="sidebar-section">Principal</div>
      <NavLink to="/dashboard" className={({ isActive }) => 'nav-item' + (isActive ? ' active' : '')}>
        <span className="nav-icon">📊</span> Dashboard
      </NavLink>
      <NavLink to="/tickets" className={({ isActive }) => 'nav-item' + (isActive ? ' active' : '')}>
        <span className="nav-icon">🎫</span> Tickets
      </NavLink>

      <div className="sidebar-section">Administración</div>
      <NavLink to="/admin" className={({ isActive }) => 'nav-item' + (isActive ? ' active' : '')}>
        <span className="nav-icon">⚙️</span> Panel Admin
      </NavLink>

      <div className="sidebar-footer">
        <div className="user-pill">
          <div className="user-avatar">{initials}</div>
          <div className="user-info">
            <div className="user-name">{user?.nickName}</div>
            <div className="user-role">{user?.tipoUsuario}</div>
          </div>
          <button onClick={handleLogout} title="Cerrar sesión" style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--text-muted)', fontSize: '16px', padding: '4px' }}>⎋</button>
        </div>
      </div>
    </aside>
  )
}
