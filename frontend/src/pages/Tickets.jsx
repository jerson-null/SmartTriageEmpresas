import { useState, useEffect, useCallback } from 'react'
import { useAuth } from '../context/AuthContext'
import { useCatalog } from '../context/useCatalog'
import { Layout } from '../components/Layout'
import { Badge } from '../components/Badge'
import { Modal } from '../components/Modal'
import { crearTicket, actualizarEstado, listarTickets } from '../api/api'

const ESTADOS = ['ABIERTO', 'EN_PROCESO', 'PENDIENTE_APROBACION', 'RESUELTO']

function ConfidenceBar({ value }) {
  const pct = parseFloat(value) || 0
  return (
    <>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--text-muted)', marginBottom: '4px' }}>
        <span>Confianza IA</span>
        <span style={{ fontWeight: 700, color: 'var(--accent2)' }}>{pct.toFixed(0)}%</span>
      </div>
      <div className="confidence-bar">
        <div className="confidence-fill" style={{ width: `${pct}%` }} />
      </div>
    </>
  )
}

function TicketRow({ ticket, onEstado, canEdit, getNombreArea, getNombreCategoria, getNombreTecnico }) {
  const [open, setOpen] = useState(false)
  const [changing, setChanging] = useState(false)

  const handleEstado = async (nuevoEstado) => {
    setChanging(true)
    try {
      await onEstado(ticket.idTicket, nuevoEstado)
      setOpen(false)
    } finally { setChanging(false) }
  }

  return (
    <>
      <tr onClick={() => setOpen(true)} style={{ cursor: 'pointer' }}>
        <td>
          <span style={{ fontFamily: 'monospace', fontWeight: 700, color: 'var(--accent)', fontSize: '13px' }}>
            {ticket.numeroTicket ?? `#${ticket.idTicket}`}
          </span>
        </td>
        <td><Badge type="estado" value={ticket.estado} /></td>
        <td><Badge type="prioridad" value={ticket.prioridad} /></td>
        <td style={{ maxWidth: 260 }}>
          <div style={{ fontSize: '12px', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
            {ticket.justificacionIA ?? '—'}
          </div>
        </td>
        <td style={{ fontSize: '12px', color: 'var(--text-muted)', textAlign: 'center' }}>
          {ticket.nivelDeConfianza ? `${parseFloat(ticket.nivelDeConfianza).toFixed(0)}%` : '—'}
        </td>
        <td style={{ fontSize: '12px', color: 'var(--text-muted)', whiteSpace: 'nowrap' }}>
          {ticket.fechaCreacion
            ? new Date(ticket.fechaCreacion).toLocaleDateString('es', { day: '2-digit', month: 'short', year: 'numeric' })
            : '—'}
        </td>
      </tr>

      {open && (
        <Modal title={`Ticket ${ticket.numeroTicket ?? '#' + ticket.idTicket}`} onClose={() => setOpen(false)}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
            <div><div className="form-label">Estado</div><Badge type="estado" value={ticket.estado} /></div>
            <div><div className="form-label">Prioridad</div><Badge type="prioridad" value={ticket.prioridad} /></div>
            <div><div className="form-label">Área</div><span style={{ fontWeight: 600 }}>{getNombreArea(ticket.idArea)}</span></div>
            <div><div className="form-label">Técnico asignado</div><span style={{ fontWeight: 600 }}>{getNombreTecnico(ticket.idSoporte)}</span></div>
            <div><div className="form-label">Categoría</div><span style={{ fontWeight: 600 }}>{getNombreCategoria(ticket.idCategoria)}</span></div>
            <div><div className="form-label">Reportado por</div><span style={{ fontWeight: 600 }}>Usuario #{ticket.idUsuario}</span></div>
          </div>
          <ConfidenceBar value={ticket.nivelDeConfianza} />
          {ticket.justificacionIA && <p className="ia-justification" style={{ marginTop: 10 }}>{ticket.justificacionIA}</p>}

          {canEdit && (
            <>
              <div className="divider" />
              <div className="form-label" style={{ marginBottom: '10px' }}>Cambiar estado del ticket</div>
              <div className="estado-btns">
                {ESTADOS.map(e => (
                  <button
                    key={e}
                    className={`estado-btn ${ticket.estado === e ? 'current' : ''}`}
                    disabled={ticket.estado === e || changing}
                    onClick={() => handleEstado(e)}
                  >
                    {e.replace(/_/g, ' ')}
                  </button>
                ))}
              </div>
            </>
          )}
          <div className="modal-actions">
            <button className="btn btn-secondary btn-sm" onClick={() => setOpen(false)}>Cerrar</button>
          </div>
        </Modal>
      )}
    </>
  )
}

export default function Tickets() {
  const { user } = useAuth()
  const { getNombreArea, getNombreCategoria, getNombreTecnico } = useCatalog()
  const isEmpleado = user?.tipoUsuario === 'Empleado'
  const isTecnico  = user?.tipoUsuario === 'Técnico'

  const [desc, setDesc]           = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [tickets, setTickets]     = useState([])
  const [loading, setLoading]     = useState(true)
  const [lastResult, setLastResult] = useState(null)
  const [error, setError]         = useState('')
  const [success, setSuccess]     = useState('')

  // ── Carga automática de tickets según tipo de usuario ──
  const fetchTickets = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      let data
      if (isEmpleado) {
        // Empleado ve sus propios tickets (los que él reportó)
        data = await listarTickets({ idUsuario: user.idUsuario })
      } else if (isTecnico) {
        // Técnico ve todos los tickets asignados a su área
        data = await listarTickets({ idArea: user.idArea })
      } else {
        data = await listarTickets()
      }
      setTickets(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [user, isEmpleado, isTecnico])

  useEffect(() => { fetchTickets() }, [fetchTickets])

  // ── Crear ticket (solo Empleado) ──
  const handleCreate = async e => {
    e.preventDefault()
    if (!desc.trim()) return
    setSubmitting(true)
    setError('')
    setSuccess('')
    setLastResult(null)
    try {
      const t = await crearTicket(user.idUsuario, desc)
      setTickets(prev => [t, ...prev])
      setLastResult(t)
      setDesc('')
      setSuccess(`✓ Ticket ${t.numeroTicket} creado y clasificado por IA`)
    } catch (e) { setError(e.message) } finally { setSubmitting(false) }
  }

  // ── Cambiar estado (solo Técnico) ──
  const handleEstado = async (idTicket, estadoNuevo) => {
    setError('')
    try {
      const updated = await actualizarEstado(idTicket, user.idUsuario, estadoNuevo)
      setTickets(prev => prev.map(t => t.idTicket === idTicket ? updated : t))
      setSuccess(`✓ Estado actualizado a "${estadoNuevo.replace(/_/g,' ')}"`)
    } catch (e) { setError(e.message) }
  }

  const titulo = isEmpleado
    ? `Mis Tickets (${tickets.length})`
    : `Tickets del Área #${user?.idArea} (${tickets.length})`

  return (
    <Layout
      title="Tickets"
      subtitle={isEmpleado
        ? 'Tus incidencias reportadas'
        : `Tickets asignados a tu área — ID Soporte: #${user?.idSoporte ?? '?'}`}
    >
      {/* ── FORMULARIO CREAR TICKET (solo Empleado) ── */}
      {isEmpleado && (
        <div className="card" style={{ marginBottom: '24px' }}>
          <div className="card-title">🎫 Nuevo Ticket</div>
          {error   && <div className="alert alert-error">⚠ {error}</div>}
          {success && <div className="alert alert-success">{success}</div>}

          <form onSubmit={handleCreate}>
            <div className="form-group">
              <label className="form-label">Descripción del problema</label>
              <textarea
                id="ticket-desc"
                className="form-textarea"
                style={{ minHeight: 100 }}
                placeholder="Describe el problema con detalle. La IA clasificará categoría, área y prioridad automáticamente..."
                value={desc}
                onChange={e => setDesc(e.target.value)}
                required
              />
            </div>
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
              <button
                id="ticket-submit"
                type="submit"
                className="btn btn-primary"
                disabled={submitting || !desc.trim()}
              >
                {submitting ? '🤖 Clasificando con IA...' : '→ Crear Ticket'}
              </button>
              <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Powered by Google Gemini
              </span>
            </div>
          </form>

          {/* Resultado IA inline */}
          {lastResult && (
            <div className="ia-result" style={{ marginTop: '16px' }}>
              <div className="ia-result-title">🤖 Clasificación automática</div>
              <div className="ia-grid">
                <div className="ia-item">
                  <label>Ticket</label>
                  <span style={{ fontFamily: 'monospace', color: 'var(--accent)' }}>{lastResult.numeroTicket}</span>
                </div>
                <div className="ia-item">
                  <label>Prioridad</label>
                  <Badge type="prioridad" value={lastResult.prioridad} />
                </div>
                <div className="ia-item">
                  <label>ID Área asignada</label>
                  <span>{lastResult.idArea ?? 'Sin asignar'}</span>
                </div>
                <div className="ia-item">
                  <label>Técnico (Soporte)</label>
                  <span>{lastResult.idSoporte ? `#${lastResult.idSoporte}` : 'Sin asignar'}</span>
                </div>
              </div>
              <ConfidenceBar value={lastResult.nivelDeConfianza} />
              {lastResult.justificacionIA && <p className="ia-justification">{lastResult.justificacionIA}</p>}
            </div>
          )}
        </div>
      )}

      {/* ── TABLA DE TICKETS ── */}
      <div className="card">
        <div className="section-header">
          <div className="section-title">{titulo}</div>
          <button
            className="btn btn-secondary btn-sm"
            onClick={fetchTickets}
            disabled={loading}
          >
            {loading ? '⏳' : '↻'} Actualizar
          </button>
        </div>

        {isTecnico && error   && <div className="alert alert-error">⚠ {error}</div>}
        {isTecnico && success && <div className="alert alert-success">{success}</div>}

        {loading ? (
          <div className="loader"><div className="spinner" /></div>
        ) : tickets.length === 0 ? (
          <div className="empty">
            <div className="empty-icon">🎫</div>
            <p>
              {isEmpleado
                ? 'No has reportado tickets aún.'
                : 'No hay tickets asignados a tu área.'}
            </p>
          </div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Número</th>
                  <th>Estado</th>
                  <th>Prioridad</th>
                  <th>Justificación IA</th>
                  <th style={{ textAlign: 'center' }}>Confianza</th>
                  <th>Fecha</th>
                </tr>
              </thead>
              <tbody>
                {tickets.map(t => (
                  <TicketRow
                    key={t.idTicket}
                    ticket={t}
                    onEstado={handleEstado}
                    canEdit={isTecnico}
                    getNombreArea={getNombreArea}
                    getNombreCategoria={getNombreCategoria}
                    getNombreTecnico={getNombreTecnico}
                  />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  )
}
