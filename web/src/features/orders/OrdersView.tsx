import type { Order } from '@/api'
import { SkeletonBlock } from '@/components'
import { formatPrice, orderStatusLabel } from '@/shared/format'
import styles from './OrdersView.module.scss'
import { CloseIcon } from '@/assets'

interface OrdersViewProps {
  orders: Order[]
  loading: boolean
  onOpenOrder: (orderId: number) => void
}

export function OrdersView({ orders, loading, onOpenOrder }: OrdersViewProps) {
  if (loading && orders.length === 0) {
    return (
      <section className={styles.section} aria-busy="true">
        <h2>Заказы</h2>
        <div className={styles.list}>
          {Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className={styles.skeletonCard}>
              <SkeletonBlock height={14} width="40%" />
              <SkeletonBlock height={12} width="25%" />
              <div className={styles.thumbs}>
                <SkeletonBlock height={40} width={40} />
                <SkeletonBlock height={40} width={40} />
              </div>
            </div>
          ))}
        </div>
      </section>
    )
  }

  return (
    <section className={styles.section}>
      <h2>Заказы</h2>

      {orders.length === 0 ? (
        <div className={styles.empty}>
          <span>Нет заказов</span>
        </div>
      ) : null}

      <div className={styles.list}>
        {orders.map((order) => (
          <div
            key={order.id}
            className={styles.card}
            onClick={() => onOpenOrder(order.id)}
          >
            <div className={styles.cardHeader}>
              <strong>Заказ #{order.id}</strong>
              <span>{orderStatusLabel(order.status)}</span>
            </div>
            <div className={styles.thumbs}>
              {order.items.map((item) =>
                item.product.images[0] ? (
                  <img
                    key={item.id}
                    className={styles.thumb}
                    src={item.product.images[0].image}
                    alt=""
                  />
                ) : (
                  <span key={item.id} className={styles.thumbEmpty}>
                    <CloseIcon />
                  </span>
                ),
              )}
            </div>
            <div className={styles.footer}>
              <span><strong>Итого:</strong> {formatPrice(order.total)}</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
