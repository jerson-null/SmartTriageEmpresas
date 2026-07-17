import { useState, useEffect, useCallback } from 'react'
import { listarAreas, listarCategorias, listarSoporte } from '../api/api'

/**
 * Hook que carga áreas, categorías y soporte una sola vez
 * y expone funciones para resolver nombres a partir de IDs.
 */
export function useCatalog() {
  const [areas,      setAreas]      = useState([])
  const [categorias, setCategorias] = useState([])
  const [soporte,    setSoporte]    = useState([])

  useEffect(() => {
    listarAreas().then(setAreas).catch(() => {})
    listarCategorias().then(setCategorias).catch(() => {})
    listarSoporte().then(setSoporte).catch(() => {})
  }, [])

  const getNombreArea = useCallback(
    (id) => areas.find(a => a.idArea === id)?.nombreArea ?? (id ? `Área #${id}` : '—'),
    [areas]
  )

  const getNombreCategoria = useCallback(
    (id) => categorias.find(c => c.idCategoria === id)?.nombreCategoria ?? (id ? `Cat. #${id}` : '—'),
    [categorias]
  )

  const getNombreTecnico = useCallback(
    (id) => {
      const s = soporte.find(s => s.idSoporte === id)
      if (!s) return id ? `Técnico #${id}` : '—'
      return `${s.nombre} ${s.apellido1}`
    },
    [soporte]
  )

  return { areas, categorias, soporte, getNombreArea, getNombreCategoria, getNombreTecnico }
}
