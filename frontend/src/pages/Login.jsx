import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { login } from '../api/api'

export default function Login() {
  const [form, setForm] = useState({ nickName: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { signIn } = useAuth()
  const navigate = useNavigate()

  const handle = e => setForm(f => ({ ...f, [e.target.name]: e.target.value }))

  const submit = async e => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const data = await login(form.nickName, form.password)
      signIn(data)
      navigate('/dashboard')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="login-page">
      <div className="login-card">
        <div className="login-logo">
          <div className="login-logo-icon">🔺</div>
          <div className="login-title">SmartTriage TI</div>
          <div className="login-sub">Mesa de Ayuda Empresarial</div>
        </div>

        {error && <div className="alert alert-error">⚠ {error}</div>}

        <form onSubmit={submit}>
          <div className="form-group">
            <label className="form-label">Usuario</label>
            <input
              id="login-nick" name="nickName" type="text"
              className="form-input" placeholder="nickName"
              value={form.nickName} onChange={handle} required autoFocus
            />
          </div>
          <div className="form-group">
            <label className="form-label">Contraseña</label>
            <input
              id="login-pass" name="password" type="password"
              className="form-input" placeholder="••••••••"
              value={form.password} onChange={handle} required
            />
          </div>
          <button id="login-btn" type="submit" className="btn btn-primary btn-full" disabled={loading} style={{ marginTop: '8px' }}>
            {loading ? '⏳ Iniciando sesión...' : '→ Iniciar Sesión'}
          </button>
        </form>

        <div style={{ marginTop: '24px', padding: '14px', background: 'rgba(255,255,255,0.03)', borderRadius: '8px', border: '1px solid var(--border)' }}>
          <div style={{ fontSize: '11px', color: 'var(--text-dim)', marginBottom: '8px', fontWeight: '600', textTransform: 'uppercase', letterSpacing: '0.08em' }}>Cuentas de prueba</div>
          {[
            ['empleado01', 'Emp01Pass!', 'Empleado'],
            ['empleado02', 'Emp02Pass!', 'Empleado'],
            ['tecnico_redes', 'Tec01Pass!', 'Técnico'],
            ['tecnico_bd', 'Tec02Pass!', 'Técnico'],
          ].map(([nick, pass, tipo]) => (
            <div key={nick} style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
              <button
                className="btn btn-secondary btn-sm"
                style={{ fontSize: '11px', padding: '3px 10px' }}
                onClick={() => setForm({ nickName: nick, password: pass })}
                type="button"
              >
                {nick}
              </button>
              <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{tipo}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
