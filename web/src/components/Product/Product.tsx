import { formatPrice } from '@/shared/format'
import type { ProductProps } from './types'
import styles from './Product.module.scss'
import { AddIcon, CartIcon, CloseIcon, SubstractIcon } from '@/assets'

export function Product({
  product,
  cartQuantity = 0,
  onAddToCart,
  onIncreaseQuantity,
  onDecreaseQuantity,
  onOpenDetails,
  isBusy = false,
}: ProductProps) {
  const atMax = product.count <= 0 || cartQuantity >= product.count
  const canOpen = Boolean(onOpenDetails)
  const inCart = cartQuantity > 0
  const canAdjust = Boolean(onIncreaseQuantity && onDecreaseQuantity)

  return (
    <article className={styles.card}>
      <div
        className={canOpen ? styles.clickable : undefined}
        onClick={canOpen ? () => onOpenDetails?.(product.id) : undefined}
        onKeyDown={
          canOpen
            ? (event) => {
                if (event.key === 'Enter' || event.key === ' ') {
                  event.preventDefault()
                  onOpenDetails?.(product.id)
                }
              }
            : undefined
        }
        role={canOpen ? 'button' : undefined}
        tabIndex={canOpen ? 0 : undefined}
      >
        <div className={styles.media}>
          {product.images[0] ? (
            <img className={styles.image} src={product.images[0].image} alt="" />
          ) : (
            <div className={styles.imageEmpty}>
              <div className={styles.imageEmptyIcon}>
                <CloseIcon />
              </div>
            </div>
          )}
        </div>
        <div className={styles.content}>
          <h3 className={styles.title}>{product.name}</h3>
          <p className={styles.description}>{product.description ?? ''}</p>
        </div>
      </div>
      <div className={styles.footer}>
        <div className={styles.footerRow}>
          <span>{formatPrice(product.price)}</span>
        </div>
        <div className={styles.actions}>
          {inCart && canAdjust ? (
            <div className={styles.qtyRow}>
              <button
                type="button"
                className={styles.qtyButton}
                onClick={(event) => {
                  event.stopPropagation()
                  onDecreaseQuantity?.(product.id, cartQuantity)
                }}
                disabled={isBusy}
                aria-label="Уменьшить количество"
              >
                <SubstractIcon />
              </button>
              <span className={styles.qtyValue} aria-live="polite">
                {cartQuantity}
              </span>
              <button
                type="button"
                className={styles.qtyButton}
                onClick={(event) => {
                  event.stopPropagation()
                  onIncreaseQuantity?.(product.id, cartQuantity)
                }}
                disabled={isBusy || atMax}
                aria-label="Увеличить количество"
              >
                <AddIcon />
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={(event) => {
                event.stopPropagation()
                onAddToCart(product.id)
              }}
              disabled={isBusy || atMax}
              className={styles.actionButton}
            >
              <CartIcon />
            </button>
          )}
        </div>
      </div>
    </article>
  )
}
