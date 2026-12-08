import { cn } from '../lib/utils'

const assetPath = (path: string) => `${import.meta.env.BASE_URL}${path.replace(/^\/+/, '')}`

// Brand badge: the AISOD 3A mark on its light app tile. Ported from apps/desktop's
// BrandMark; the installer has no theme system so it always uses the light tile.
// Rendered by scripts/aisod_icons.py from assets/aisod3a.
export function BrandMark({ className, ...props }: React.ComponentProps<'span'>) {
  return (
    <span className={cn('inline-flex size-14 shrink-0 items-center justify-center', className)} {...props}>
      <img alt="" className="size-full object-contain" src={assetPath('aisod-3a.png')} />
    </span>
  )
}
