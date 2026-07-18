/* API layer — todos los llamados al backend */
const BASE = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '') + '/api'

async function request(method, path, body) {
  const opts = {
    method,
    headers: { 'Content-Type': 'application/json' },
  }
  if (body !== undefined) opts.body = JSON.stringify(body)
  const res = await fetch(BASE + path, opts)
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.detail || `Error ${res.status}`)
  return data
}

// ── Auth ──────────────────────────────────────────────
export const login = (nickName, password) =>
  request('POST', '/login', { nickName, password })

// ── Catálogos (para resolver nombres) ─────────────────
export const listarAreas      = () => request('GET', '/areas')
export const listarCategorias = () => request('GET', '/categorias')
export const listarSoporte    = () => request('GET', '/soporte')

// ── Empresas ──────────────────────────────────────────
export const crearEmpresa = (nombreEmpresa, rubro) =>
  request('POST', '/empresas', { nombreEmpresa, rubro })

// ── Áreas ─────────────────────────────────────────────
export const crearArea = (idEmpresa, nombreArea) =>
  request('POST', '/areas', { idEmpresa, nombreArea })

// ── Categorías ────────────────────────────────────────
export const crearCategoria = (nombreCategoria) =>
  request('POST', '/categorias', { nombreCategoria })

// ── Usuarios ──────────────────────────────────────────
export const crearUsuario = (data) =>
  request('POST', '/usuarios', data)

// ── Soporte ───────────────────────────────────────────
export const actualizarResponsable = (idSoporte, responsable) =>
  request('PATCH', `/soporte/${idSoporte}/area-responsable`, { responsable })

export const actualizarActivo = (idSoporte, activo) =>
  request('PATCH', `/soporte/${idSoporte}/activo`, { activo })

// ── Tickets ───────────────────────────────────────────
export const listarTickets = ({ idUsuario, idArea, idSoporte } = {}) => {
  const params = new URLSearchParams()
  if (idUsuario !== undefined) params.set('idUsuario', idUsuario)
  if (idArea    !== undefined) params.set('idArea',    idArea)
  if (idSoporte !== undefined) params.set('idSoporte', idSoporte)
  const qs = params.toString()
  return request('GET', `/tickets${qs ? '?' + qs : ''}`)
}

export const crearTicket = (idUsuario, descripcion) =>
  request('POST', '/tickets', { idUsuario, descripcion })

export const actualizarEstado = (idTicket, idUsuario, estadoNuevo) =>
  request('PATCH', `/tickets/${idTicket}/estado`, { idUsuario, estadoNuevo })
