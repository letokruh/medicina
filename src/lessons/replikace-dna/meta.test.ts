// A lesson made on request without workbook pages goes live members-only and says no person has read it.
import { expect, it } from 'vitest'
import meta from './meta.json'

it('is members-only and its card says it was made on request without workbook pages and not yet read by a person', () => {
  expect(meta.access).toBe('premium')
  expect(meta.provenance).toMatch(/na přání bez stránek pracovního sešitu/)
  expect(meta.provenance).toMatch(/člověk ji zatím nečetl/)
})
