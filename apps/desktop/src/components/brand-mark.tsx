import { cn } from '@/lib/utils'
import { useTheme } from '@/themes'

const assetPath = (path: string) => `${import.meta.env.BASE_URL}${path.replace(/^\/+/, '')}`

// Brand badge: the AISOD 3A mark (an A in three layers) on its app tile, theme-aware —
// light mode shows the white tile, dark mode the night tile. The PNGs carry the rounded
// tile and transparent corners. Rendered by scripts/aisod_icons.py from assets/aisod3a;
// size via className (default size-14).
export function BrandMark({ className, ...props }: React.ComponentProps<'span'>) {
  const { renderedMode } = useTheme()
  const dark = renderedMode === 'dark'

  return (
    <span className={cn('inline-flex size-14 shrink-0 items-center justify-center', className)} {...props}>
      <img alt="" className="size-full object-contain" src={assetPath(dark ? 'aisod-3a-dark.png' : 'aisod-3a.png')} />
    </span>
  )
}
