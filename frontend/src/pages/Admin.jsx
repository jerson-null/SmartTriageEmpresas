import { useState } from 'react'
import { Layout } from '../components/Layout'
import {
  crearEmpresa, crearArea, crearCategoria,
  crearUsuario, actualizarResponsable, actualizarActivo,
} from '../api/api'

/* ── helpers ── */
function useForm(init) {
  const [form, setForm] = useState(init)
  const handle = e => setForm(f => ({ ...f, [e.target.name]: e.target.value }))
  const reset  = () => setForm(init)
  return [form, handle, reset, setForm]
}

function Feedback({ error, success }) {
  return <>
    {error   && <div className="alert alert-error">⚠ {error}</div>}
    {success && <div className="alert alert-success">{success}</div>}
  </>
}

/* ══════════════ PANEL EMPRESAS ══════════════ */
function PanelEmpresas() {
  const [form, handle, reset] = useForm({ nombreEmpresa: '', rubro: '' })
  const [list, setList]       = useState([])
  const [err, setErr]         = useState('')
  const [ok, setOk]           = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async e => {
    e.preventDefault(); setErr(''); setOk(''); setLoading(true)
    try {
      const d = await crearEmpresa(form.nombreEmpresa, form.rubro)
      setList(l => [d, ...l]); reset()
      setOk(`✓ Empresa "${d.nombreEmpresa}" creada (ID: ${d.idEmpresa})`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="card" style={{ maxWidth: 480, marginBottom: 20 }}>
        <div className="card-title">🏢 Nueva Empresa</div>
        <Feedback error={err} success={ok} />
        <form onSubmit={submit}>
          <div className="form-group">
            <label className="form-label">Nombre de la empresa</label>
            <input id="emp-nombre" name="nombreEmpresa" className="form-input" placeholder="Tech Solutions S.A." value={form.nombreEmpresa} onChange={handle} required />
          </div>
          <div className="form-group">
            <label className="form-label">Rubro</label>
            <input id="emp-rubro" name="rubro" className="form-input" placeholder="Tecnología, Finanzas..." value={form.rubro} onChange={handle} required />
          </div>
          <button id="emp-submit" type="submit" className="btn btn-primary" disabled={loading}>{loading ? '⏳ Guardando...' : '+ Crear Empresa'}</button>
        </form>
      </div>
      {list.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Nombre</th><th>Rubro</th></tr></thead>
            <tbody>{list.map(e => <tr key={e.idEmpresa}><td>#{e.idEmpresa}</td><td>{e.nombreEmpresa}</td><td>{e.rubro}</td></tr>)}</tbody>
          </table>
        </div>
      )}
    </div>
  )
}

/* ══════════════ PANEL ÁREAS ══════════════ */
function PanelAreas() {
  const [form, handle, reset] = useForm({ idEmpresa: '', nombreArea: '' })
  const [list, setList]       = useState([])
  const [err, setErr]         = useState('')
  const [ok, setOk]           = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async e => {
    e.preventDefault(); setErr(''); setOk(''); setLoading(true)
    try {
      const d = await crearArea(Number(form.idEmpresa), form.nombreArea)
      setList(l => [d, ...l]); reset()
      setOk(`✓ Área "${d.nombreArea}" creada (ID: ${d.idArea})`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="card" style={{ maxWidth: 480, marginBottom: 20 }}>
        <div className="card-title">📍 Nueva Área</div>
        <Feedback error={err} success={ok} />
        <form onSubmit={submit}>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">ID Empresa</label>
              <input id="area-empresa" name="idEmpresa" type="number" className="form-input" placeholder="1" value={form.idEmpresa} onChange={handle} required />
            </div>
            <div className="form-group">
              <label className="form-label">Nombre del área</label>
              <input id="area-nombre" name="nombreArea" className="form-input" placeholder="Redes, Desarrollo..." value={form.nombreArea} onChange={handle} required />
            </div>
          </div>
          <button id="area-submit" type="submit" className="btn btn-primary" disabled={loading}>{loading ? '⏳ Guardando...' : '+ Crear Área'}</button>
        </form>
      </div>
      {list.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Área</th><th>ID Empresa</th></tr></thead>
            <tbody>{list.map(a => <tr key={a.idArea}><td>#{a.idArea}</td><td>{a.nombreArea}</td><td>#{a.idEmpresa}</td></tr>)}</tbody>
          </table>
        </div>
      )}
    </div>
  )
}

/* ══════════════ PANEL CATEGORÍAS ══════════════ */
function PanelCategorias() {
  const [nombre, setNombre]   = useState('')
  const [list, setList]       = useState([])
  const [err, setErr]         = useState('')
  const [ok, setOk]           = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async e => {
    e.preventDefault(); setErr(''); setOk(''); setLoading(true)
    try {
      const d = await crearCategoria(nombre)
      setList(l => [d, ...l]); setNombre('')
      setOk(`✓ Categoría "${d.nombreCategoria}" creada (ID: ${d.idCategoria})`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="card" style={{ maxWidth: 480, marginBottom: 20 }}>
        <div className="card-title">🗂 Nueva Categoría</div>
        <Feedback error={err} success={ok} />
        <form onSubmit={submit}>
          <div className="form-group">
            <label className="form-label">Nombre de categoría</label>
            <input id="cat-nombre" className="form-input" placeholder="Ej: Aplicaciones Móviles" value={nombre} onChange={e => setNombre(e.target.value)} required />
          </div>
          <button id="cat-submit" type="submit" className="btn btn-primary" disabled={loading}>{loading ? '⏳ Guardando...' : '+ Crear Categoría'}</button>
        </form>
      </div>
      {list.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Categoría</th></tr></thead>
            <tbody>{list.map(c => <tr key={c.idCategoria}><td>#{c.idCategoria}</td><td>{c.nombreCategoria}</td></tr>)}</tbody>
          </table>
        </div>
      )}
    </div>
  )
}

/* ══════════════ PANEL USUARIOS ══════════════ */
function PanelUsuarios() {
  const [form, handle, reset] = useForm({
    idEmpresa: '', idArea: '', nombre: '', apellido1: '',
    apellido2: '', nickName: '', password: '', correo: '',
  })
  const [list, setList]       = useState([])
  const [err, setErr]         = useState('')
  const [ok, setOk]           = useState('')
  const [loading, setLoading] = useState(false)

  const submit = async e => {
    e.preventDefault(); setErr(''); setOk(''); setLoading(true)
    try {
      const payload = { ...form, idEmpresa: Number(form.idEmpresa), idArea: Number(form.idArea) }
      const d = await crearUsuario(payload)
      setList(l => [d, ...l]); reset()
      setOk(`✓ Usuario "${d.nickName}" creado (ID: ${d.idUsuario})`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="card" style={{ marginBottom: 20 }}>
        <div className="card-title">👤 Nuevo Usuario</div>
        <Feedback error={err} success={ok} />
        <form onSubmit={submit}>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">ID Empresa</label>
              <input id="usr-empresa" name="idEmpresa" type="number" className="form-input" placeholder="1" value={form.idEmpresa} onChange={handle} required />
            </div>
            <div className="form-group">
              <label className="form-label">ID Área</label>
              <input id="usr-area" name="idArea" type="number" className="form-input" placeholder="2" value={form.idArea} onChange={handle} required />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Nombre</label>
              <input id="usr-nombre" name="nombre" className="form-input" placeholder="Juan" value={form.nombre} onChange={handle} required />
            </div>
            <div className="form-group">
              <label className="form-label">Apellido 1</label>
              <input id="usr-ap1" name="apellido1" className="form-input" placeholder="García" value={form.apellido1} onChange={handle} required />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Apellido 2 (opcional)</label>
              <input id="usr-ap2" name="apellido2" className="form-input" placeholder="López" value={form.apellido2} onChange={handle} />
            </div>
            <div className="form-group">
              <label className="form-label">Nick / Usuario</label>
              <input id="usr-nick" name="nickName" className="form-input" placeholder="jgarcia" value={form.nickName} onChange={handle} required />
            </div>
          </div>
          <div className="form-row">
            <div className="form-group">
              <label className="form-label">Correo electrónico</label>
              <input id="usr-correo" name="correo" type="email" className="form-input" placeholder="juan@empresa.com" value={form.correo} onChange={handle} required />
            </div>
            <div className="form-group">
              <label className="form-label">Contraseña</label>
              <input id="usr-pass" name="password" type="password" className="form-input" placeholder="Mínimo 6 caracteres" value={form.password} onChange={handle} required minLength={6} />
            </div>
          </div>
          <button id="usr-submit" type="submit" className="btn btn-primary" disabled={loading}>{loading ? '⏳ Creando...' : '+ Crear Usuario'}</button>
        </form>
      </div>
      {list.length > 0 && (
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Nick</th><th>Nombre</th><th>Correo</th><th>Área</th></tr></thead>
            <tbody>{list.map(u => <tr key={u.idUsuario}><td>#{u.idUsuario}</td><td>{u.nickName}</td><td>{u.nombre} {u.apellido1}</td><td>{u.correo}</td><td>#{u.idArea}</td></tr>)}</tbody>
          </table>
        </div>
      )}
    </div>
  )
}

/* ══════════════ PANEL SOPORTE ══════════════ */
function PanelSoporte() {
  const [idS, setIdS]         = useState('')
  const [responsable, setRes] = useState(true)
  const [activo, setAct]      = useState(true)
  const [err, setErr]         = useState('')
  const [ok, setOk]           = useState('')
  const [loading, setLoading] = useState(false)

  const handleResp = async () => {
    if (!idS) return; setErr(''); setOk(''); setLoading(true)
    try {
      await actualizarResponsable(Number(idS), responsable)
      setOk(`✓ ID Soporte #${idS}: responsable → ${responsable}`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  const handleActivo = async () => {
    if (!idS) return; setErr(''); setOk(''); setLoading(true)
    try {
      await actualizarActivo(Number(idS), activo)
      setOk(`✓ ID Soporte #${idS}: activo → ${activo}`)
    } catch (e) { setErr(e.message) } finally { setLoading(false) }
  }

  return (
    <div>
      <div className="card" style={{ maxWidth: 520 }}>
        <div className="card-title">🛠 Gestionar Soporte</div>
        <Feedback error={err} success={ok} />
        <div className="form-group">
          <label className="form-label">ID Soporte</label>
          <input id="sop-id" type="number" className="form-input" placeholder="1" value={idS} onChange={e => setIdS(e.target.value)} />
        </div>
        <div className="divider" />
        <div style={{ display: 'flex', gap: '24px', flexWrap: 'wrap', marginBottom: '20px' }}>
          <div>
            <div className="form-label" style={{ marginBottom: '10px' }}>¿Es responsable?</div>
            <label className="toggle-wrap" style={{ cursor: 'pointer' }}>
              <span className="toggle">
                <input id="sop-responsable" type="checkbox" checked={responsable} onChange={e => setRes(e.target.checked)} />
                <span className="toggle-slider" />
              </span>
              <span style={{ fontSize: '13px', fontWeight: 600 }}>{responsable ? 'Responsable' : 'No responsable'}</span>
            </label>
          </div>
          <div>
            <div className="form-label" style={{ marginBottom: '10px' }}>¿Está activo?</div>
            <label className="toggle-wrap" style={{ cursor: 'pointer' }}>
              <span className="toggle">
                <input id="sop-activo" type="checkbox" checked={activo} onChange={e => setAct(e.target.checked)} />
                <span className="toggle-slider" />
              </span>
              <span style={{ fontSize: '13px', fontWeight: 600 }}>{activo ? 'Activo' : 'Inactivo'}</span>
            </label>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
          <button id="sop-btn-resp" className="btn btn-primary btn-sm" onClick={handleResp} disabled={loading || !idS}>
            Actualizar Responsable
          </button>
          <button id="sop-btn-activo" className="btn btn-secondary btn-sm" onClick={handleActivo} disabled={loading || !idS}>
            Actualizar Activo
          </button>
        </div>

        <div className="divider" />
        <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
          <strong style={{ color: 'var(--text)' }}>Técnicos actuales:</strong>
          <div style={{ marginTop: '8px', display: 'flex', flexDirection: 'column', gap: '4px' }}>
            <div>ID 1 → Andrés López (Redes)</div>
            <div>ID 2 → Patricia Guerrero (Base de Datos)</div>
            <div>ID 3 → Roberto Castillo (Infraestructura)</div>
          </div>
        </div>
      </div>
    </div>
  )
}

/* ══════════════ ADMIN PAGE ══════════════ */
const TABS = [
  { id: 'empresas',    label: '🏢 Empresas',   Panel: PanelEmpresas },
  { id: 'areas',       label: '📍 Áreas',       Panel: PanelAreas },
  { id: 'categorias',  label: '🗂 Categorías',  Panel: PanelCategorias },
  { id: 'usuarios',    label: '👤 Usuarios',    Panel: PanelUsuarios },
  { id: 'soporte',     label: '🛠 Soporte',     Panel: PanelSoporte },
]

export default function Admin() {
  const [tab, setTab] = useState('empresas')
  const current = TABS.find(t => t.id === tab)

  return (
    <Layout title="Panel de Administración" subtitle="Gestiona empresas, áreas, categorías, usuarios y soporte">
      <div className="tabs">
        {TABS.map(t => (
          <button key={t.id} id={`tab-${t.id}`} className={`tab-btn ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>
      <current.Panel />
    </Layout>
  )
}
