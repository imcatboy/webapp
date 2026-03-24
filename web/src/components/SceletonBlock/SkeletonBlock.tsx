import styles from './SkeletonBlock.module.scss'
import type { SkeletonBlockProps } from './types'

export function SkeletonBlock({ className, height = 14, width = '100%' }: SkeletonBlockProps) {
  return (
    <span
      className={`${styles.block} ${className ?? ''}`.trim()}
      style={{ height, width, minHeight: height }}
      aria-hidden
    />
  )
}
