import { describe, expect, it } from 'vitest'
import { formatFechaPartido, tieneHora } from '@/utils/fechas'

describe('formatFechaPartido', () => {
  it('muestra solo el día cuando el partido hereda la fecha de la jornada', () => {
    expect(tieneHora('2027-01-15T00:00:00Z')).toBe(false)
    expect(formatFechaPartido('2027-01-15T00:00:00Z')).toBe('15/01/2027')
    expect(formatFechaPartido('2027-06-15T00:00:00+00:00')).toBe('15/06/2027')
  })

  it('muestra día y hora cuando el docente puso una hora', () => {
    expect(tieneHora('2027-01-15T09:30:00Z')).toBe(true)
    const texto = formatFechaPartido('2027-01-15T09:30:00Z')
    expect(texto).toContain('15/01/2027')
    expect(texto).toMatch(/\d{2}:30/)
  })

  it('devuelve vacío sin fecha o con una fecha inválida', () => {
    expect(formatFechaPartido(null)).toBe('')
    expect(formatFechaPartido('no-es-fecha')).toBe('')
  })
})
