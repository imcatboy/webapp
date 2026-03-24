import type { Cart } from '@/api'
import { SkeletonBlock } from '@/components'
import { formatPrice } from '@/shared/format'
import styles from './CartView.module.scss'
import { AddIcon, ShoppingBagIcon, SubstractIcon, TrashIcon } from '@/assets'

interface CartViewProps {
  cart: Cart | null
  initialLoading: boolean
  onIncrease: (productId: number, quantity: number) => void
  onDecrease: (productId: number, quantity: number) => void
  onRemove: (productId: number) => void
  onClear: () => void
  onCheckout: () => void
}

export function CartView({
  cart,
  initialLoading,
  onIncrease,
  onDecrease,
  onRemove,
  onClear,
  onCheckout,
}: CartViewProps) {
  if (initialLoading && !cart) {
    return (
      <section className={styles.section} aria-busy="true">
        <header className={styles.header}>
          <h2>Корзина</h2>
        </header>
        <div className={styles.skeletonList}>
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className={styles.skeletonItem}>
              <SkeletonBlock height={16} width="50%" />
              <SkeletonBlock height={14} width="30%" />
            </div>
          ))}
        </div>
      </section>
    )
  }

  const empty = !cart || cart.items.length === 0

  return (
    <section className={styles.section}>
      <header className={styles.header}>
        <h2>Корзина</h2>
        <button className={`${styles.deleteButton} ${styles.buttonWithIcon}`} type="button" onClick={onClear} disabled={empty}>
          <span>Очистить</span>
          <TrashIcon />
        </button>
      </header>

      {empty ? (
        <div className={styles.empty}>
          <span>Пусто</span>
        </div>
      ) : <div className={styles.list}>
        {cart?.items.map((item) => {
          const atMax = item.quantity >= item.product.count
          return (
            <article key={item.id} className={styles.item}>
              <div className={styles.itemMain}>
                <strong>{item.product.name}</strong>
                <span>{formatPrice(item.total)}</span>
              </div>
              <div className={styles.actions}>
                <button type="button" className={styles.buttonIcon} onClick={() => onDecrease(item.product.id, item.quantity)}>
                  <SubstractIcon />
                </button>
                <span>{item.quantity}</span>
                <button type="button" className={styles.buttonIcon} onClick={() => onIncrease(item.product.id, item.quantity)} disabled={atMax}>
                  <AddIcon />
                </button>
                <button className={`${styles.deleteButton} ${styles.buttonIcon}`} type="button" onClick={() => onRemove(item.product.id)}>
                  <TrashIcon />
                </button>
              </div>
            </article>
          )
        })}
      </div>}

      <footer className={styles.footer}>
        <span><b>Итого:</b> {formatPrice(cart?.total ?? 0)}</span>
        <button type="button" className={styles.buttonWithIcon} onClick={onCheckout} disabled={empty}>
          <span>Оформить</span>
          <ShoppingBagIcon />
        </button>
      </footer>
    </section>
  )
}
