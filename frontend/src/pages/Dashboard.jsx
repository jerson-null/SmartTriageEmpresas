import { useAuth } from '../context/AuthContext'
import { useCatalog } from '../context/useCatalog'
import { Layout } from '../components/Layout'

export default function Dashboard() {
  const { user } = useAuth()
  const { getNombreArea } = useCatalog()

  const isEmpleado = user?.tipoUsuario === 'Empleado'
  const isTecnico  = user?.tipoUsuario === 'Técnico'
  const nombreArea = user?.nombreArea ?? getNombreArea(user?.idArea)

  return (
    <Layout
      title={`Bienvenido, ${user?.nombre ?? user?.nickName} 👋`}
      subtitle={isEmpleado
        ? 'Empleado — puedes reportar incidencias y seguir tus tickets'
        : 'Técnico de Soporte — gestiona y resuelve tickets de tu área'}
    >
      {/* ── Stats ── */}
      <div className="stats-grid">
        <div className="stat-card">
          <span className="stat-icon">{isEmpleado ? '🙋' : '🔧'}</span>
          <div>
            <div className="stat-value" style={{ fontSize: '18px', background: 'linear-gradient(135deg,var(--accent),var(--accent2))', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              {user?.tipoUsuario}
            </div>
            <div className="stat-label">Tipo de usuario</div>
          </div>
        </div>

        <div className="stat-card">
          <span className="stat-icon">🙍</span>
          <div>
            <div className="stat-value" style={{ fontSize: '18px' }}>
              {user?.nombre} {user?.apellido1 ?? ''}
            </div>
            <div className="stat-label">Nombre completo</div>
          </div>
        </div>

        <div className="stat-card">
          <span className="stat-icon">📍</span>
          <div>
            <div className="stat-value" style={{ fontSize: '18px' }}>{nombreArea}</div>
            <div className="stat-label">Área asignada</div>
          </div>
        </div>

        <div className="stat-card">
          <span className="stat-icon">✉️</span>
          <div>
            <div className="stat-value" style={{ fontSize: '13px', fontWeight: 500 }}>{user?.correo}</div>
            <div className="stat-label">Correo</div>
          </div>
        </div>
      </div>

      {/* ── Cards de acceso rápido ── */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '16px' }}>

        {isEmpleado && (
          <div className="card">
            <div className="card-title">🎫 Reportar Incidencia</div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '16px' }}>
              Describe tu problema y la IA clasificará automáticamente la categoría, área técnica y prioridad.
            </p>
            <a href="/tickets" className="btn btn-primary btn-sm">→ Crear nuevo ticket</a>
          </div>
        )}

        {isTecnico && (
          <div className="card">
            <div className="card-title">📋 Tickets del Área — {nombreArea}</div>
            <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '16px' }}>
              Gestiona los tickets asignados a tu área. Actualiza el estado y registra el historial de cambios.
            </p>
            <a href="/tickets" className="btn btn-primary btn-sm">→ Ver tickets</a>
          </div>
        )}

        <div className="card">
          <div className="card-title">🤖 Clasificación por IA</div>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '12px' }}>
            Todos los tickets se clasifican automáticamente con <strong style={{ color: 'var(--accent2)' }}>Google Gemini</strong>.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {[
              ['🗂', 'Categoría',     'Infraestructura, Redes, BD...'],
              ['📍', 'Área técnica',  'Asignación automática'],
              ['🔴', 'Prioridad',     'BAJA → URGENTE'],
              ['📊', 'Confianza',     'Porcentaje de certeza'],
            ].map(([icon, label, val]) => (
              <div key={label} style={{ display: 'flex', gap: '8px', fontSize: '12px', color: 'var(--text-muted)', alignItems: 'center' }}>
                <span>{icon}</span>
                <span style={{ color: 'var(--text)', fontWeight: 600, minWidth: 90 }}>{label}</span>
                <span>{val}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-title">⚙️ Administración</div>
          <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.6, marginBottom: '16px' }}>
            Gestiona empresas, áreas, categorías, usuarios y personal de soporte.
          </p>
          <a href="/admin" className="btn btn-secondary btn-sm">→ Panel de Admin</a>
        </div>
      </div>

      {/* ── Estado del sistema ── */}
      <div className="card" style={{ marginTop: '16px' }}>
        <div className="card-title">📡 Estado del sistema</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
          {[
            ['🟢', 'API FastAPI',     'localhost:8000'],
            ['🟢', 'PostgreSQL',      'helpdesk_postgres:5432'],
            ['🤖', 'Gemini IA',       'gemini-3.1-flash-lite'],
            ['🐳', 'Docker',          'Contenedores activos'],
          ].map(([icon, name, detail]) => (
            <div key={name} style={{ display: 'flex', gap: '10px', alignItems: 'center', padding: '10px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', border: '1px solid var(--border)' }}>
              <span style={{ fontSize: '18px' }}>{icon}</span>
              <div>
                <div style={{ fontWeight: 600, fontSize: '13px' }}>{name}</div>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{detail}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}
