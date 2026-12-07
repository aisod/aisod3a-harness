import { describe, expect, it } from 'vitest'

import { brandCatalog, brandText, withAisodOnboarding } from './aisod-brand'
import { TRANSLATIONS } from './catalog'

describe('AISOD 3A brand pass', () => {
  it('renames the product and the command', () => {
    expect(brandText("Let's get you setup with Hermes Agent")).toBe("Let's get you setup with AISOD 3A")
    expect(brandText('Hermes Desktop is up to date')).toBe('AISOD 3A is up to date')
    expect(brandText('Run `hermes update` first')).toBe('Run `aisod3a update` first')
  })

  it('leaves paths, env vars, packages and Hermes Cloud alone', () => {
    for (const text of ['~/.hermes/logs', 'HERMES_HOME', 'hermes-agent', 'Hermes Cloud', 'https://example.com/hermes x']) {
      expect(brandText(text)).toBe(text)
    }
  })

  it('brands string leaves and function results', () => {
    const catalog = brandCatalog({ nested: { title: 'Hermes', greet: (who: string) => `${who}, meet Hermes` } })

    expect(catalog.nested.title).toBe('AISOD 3A')
    expect(catalog.nested.greet('Ada')).toBe('Ada, meet AISOD 3A')
  })

  it('makes offline the recommended English start', () => {
    const en = withAisodOnboarding({ onboarding: { localModelsTitle: 'Run models locally', other: 'x' } })

    expect(en.onboarding.localModelsTitle).toBe('Offline on this computer')
    expect(en.onboarding.other).toBe('x')
  })

  it('applies to the bundled English catalog', () => {
    expect(TRANSLATIONS.en.onboarding.headerTitle).toBe('Set up AISOD 3A')
    expect(JSON.stringify(TRANSLATIONS.en)).not.toMatch(/\bHermes Agent\b/)
  })
})
