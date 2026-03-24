import type { Order } from '@/api'
import { SkeletonBlock } from '@/components'
import { formatPrice, orderStatusLabel } from '@/shared/format'
import styles from './OrderDetailsView.module.scss'
import { CloseIcon } from '@/assets'

interface OrderDetailsViewProps {
  order: Order | null
  loading: boolean
}

export function OrderDetailsView({ order, loading }: OrderDetailsViewProps) {
  if (loading) {
    return (
      <section className={styles.section} aria-busy="true">
        <div className={styles.skeleton}>
          <SkeletonBlock height={20} width="40%" />
          <SkeletonBlock height={14} width="100%" />
          <SkeletonBlock height={72} width="100%" />
        </div>
      </section>
    )
  }

  if (!order) {
    return (
      <section className={styles.section}>
      </section>
    )
  }

  return (
    <section className={styles.section}>
      <header className={styles.header}>
        <h2>Заказ #{order.id}</h2>
        <span>{orderStatusLabel(order.status)}</span>
      </header>

      <div className={styles.body}>
        <div className={styles.meta}>
          <p><strong>Получатель:</strong> {order.full_name}</p>
          <p><strong>Адрес:</strong> {order.address}</p>
        </div>

        <div className={styles.items}>
          {order.items.map((item) => (
            <article key={item.id} className={styles.item}>
              {item.product.images[0] ? (
                <img className={styles.itemImage} src={item.product.images[0].image} alt="" />
              ) : (
                <div className={styles.itemImageEmpty}>
                  <CloseIcon />
                </div>
              )}
              <div className={styles.itemContent}>
                <strong className={styles.productName}>{item.product.name}</strong>
                <p className={styles.description}>{item.product.description ?? ''}</p>
                <span>
                  {item.quantity} × {formatPrice(item.price)}
                </span>
              </div>
            </article>
          ))}
        </div>

        <footer className={styles.footer}>
          <span><strong>Итого:</strong> {formatPrice(order.total)}</span>
        </footer>
      </div>
    </section>
  )
}
