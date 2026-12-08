// AISOD 3A brand pass over the desktop's text catalogs.
//
// Upstream's catalogs say "Hermes" / "Hermes Agent" and `hermes <command>`. Rather than edit
// ~400 upstream strings (and every merge after), each bundled catalog goes through brandCatalog()
// once at load: string leaves and the strings that function leaves return are rewritten.
// Paths (~/.hermes), env vars (HERMES_HOME), package names (hermes-agent) and "Hermes Cloud"
// (an upstream service) are left alone. See AISOD.md.

export const AISOD_PRODUCT_NAME = 'AISOD 3A'
export const AISOD_CLI_COMMAND = 'aisod3a'

// The first-run picker's AISOD rows (English). The AISOD Portal hands out free keys for its
// OpenAI-compatible API; hermes_cli/aisod_brand.py holds the same addresses for the CLI.
export const AISOD_FREE_TITLE = 'AISOD free (online)'
export const AISOD_FREE_BADGE = 'Free'
export const AISOD_FREE_PITCH = 'A free AISOD Portal key: online models without your own API key'
export const AISOD_PORTAL_URL = 'https://aisod-portal.lovable.app/portal'
export const AISOD_PORTAL_API_BASE = 'https://aisod-portal.lovable.app/api/public/v1'
export const AISOD_PORTAL_MODEL = 'aisod/free'
/** Picker-only id of the AISOD free option; saved as a custom endpoint, never as an env var. */
export const AISOD_PORTAL_KEY_ENV = 'AISOD_PORTAL_KEY'

// English onboarding text in AISOD 3A terms: offline is the recommended start.
export const AISOD_ONBOARDING_EN = {
  headerTitle: 'Set up AISOD 3A',
  headerDesc: 'Pick how AISOD 3A thinks. Offline works without internet, free and private, on this computer.',
  localModelsTitle: 'Offline on this computer',
  localModelsPitch: 'Free and private: download a model once, then chat without internet',
  openRouterPitch: 'Your own OpenRouter key: hundreds of online models'
} as const

const NAME_RE = /\bHermes(?: Agent| Desktop)?\b(?! Cloud)/g
const CMD_RE = /(?<![\w./\\~-])hermes(?=(?: [a-z]| ?[`'")]|$|[.,:;]))/g

export function brandText(text: string): string {
  if (!text.includes('ermes')) {
    return text
  }

  return text.replace(NAME_RE, AISOD_PRODUCT_NAME).replace(CMD_RE, AISOD_CLI_COMMAND)
}

function brandValue(value: unknown): unknown {
  if (typeof value === 'string') {
    return brandText(value)
  }

  if (typeof value === 'function') {
    const fn = value as (...args: unknown[]) => unknown

    return (...args: unknown[]) => brandValue(fn(...args))
  }

  if (Array.isArray(value)) {
    return value.map(brandValue)
  }

  if (value && typeof value === 'object' && Object.getPrototypeOf(value) === Object.prototype) {
    return Object.fromEntries(Object.entries(value).map(([key, inner]) => [key, brandValue(inner)]))
  }

  return value
}

/** A copy of *catalog* with every user-visible product name and command in AISOD 3A terms. */
export function brandCatalog<T>(catalog: T): T {
  return brandValue(catalog) as T
}

/** The English catalog with AISOD 3A's onboarding text on top of the brand pass. */
export function withAisodOnboarding<T extends { onboarding: object }>(catalog: T): T {
  return { ...catalog, onboarding: { ...catalog.onboarding, ...AISOD_ONBOARDING_EN } }
}
