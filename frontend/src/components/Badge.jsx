export function Badge({ type, value }) {
  const cls = `badge badge-${value?.toLowerCase()}`
  const labels = {
    BAJA: '● Baja', MEDIA: '● Media', ALTA: '▲ Alta', URGENTE: '🔴 Urgente',
    ABIERTO: 'Abierto', EN_PROCESO: 'En Proceso',
    RESUELTO: '✓ Resuelto', PENDIENTE_APROBACION: '⏳ Pendiente',
  }
  return <span className={cls}>{labels[value] ?? value}</span>
}
