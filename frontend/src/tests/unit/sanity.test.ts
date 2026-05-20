import { describe, it, expect } from 'vitest'

describe('Project setup', () => {
  it('vitest is configured correctly', () => {
    expect(1 + 1).toBe(2)
  })

  it('jsdom environment is available', () => {
    expect(document).toBeDefined()
    expect(window).toBeDefined()
  })
})
