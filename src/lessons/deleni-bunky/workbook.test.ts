// The Mitóza track follows Agnes's workbook, Základní biologické principy.
import { describe, expect, it } from 'vitest'
import lesson from './lesson.ts'

describe('Mitóza track follows the workbook', () => {
  const steps = lesson.tracks.find((t) => t.id === 'mitoza')!.steps
  const names = steps.map((s) => s.name)

  it('goes G₁, S, G₂, then the four phases of mitosis in order, with no prometaphase step', () => {
    expect(names.slice(0, 7)).toEqual(['G₁ fáze', 'S fáze', 'G₂ fáze', 'Profáze', 'Metafáze', 'Anafáze', 'Telofáze'])
    expect(names.some((n) => /prometa/i.test(n))).toBe(false)
  })

  it('names the checkpoints K₁ and K₂ and the exit to G₀, and keeps prometaphase inside profáze', () => {
    const text = (n: string) => steps.find((s) => s.name === n)!.desc
    expect(text('G₁ fáze')).toMatch(/K₁/)
    expect(text('G₁ fáze')).toMatch(/G₀/)
    expect(text('G₂ fáze')).toMatch(/K₂/)
    expect(text('Profáze')).toMatch(/prometafáz/i)
  })
})
