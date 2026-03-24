import { useMemo, useState } from 'react'
import type { Cart, Product } from '@/api'
import { SkeletonBlock } from '@/components'
import { formatPrice } from '@/shared/format'
import styles from './ProductDetailsView.module.scss'
import { AddIcon, CloseIcon, LeftArrowIcon, RightArrowIcon, SubstractIcon, TrashIcon } from '@/assets'

interface ProductDetailsViewProps {
  product: Product | null
  cart: Cart | null
  loading: boolean
  onIncrease: (productId: number, currentQuantity: number) => void
  onDecrease: (productId: number, currentQuantity: number) => void
}

function ProductImageGallery({ product }: { product: Product }) {
  const [imageIndex, setImageIndex] = useState(0)
  const images = product.images ?? []
  const safeIndex = imageIndex >= images.length ? 0 : imageIndex
  const currentImage = images[safeIndex]

  return (
    <div className={styles.gallery}>
      {currentImage ? (
        <img className={styles.image} src={currentImage.image} alt="" />
      ) : (
        <div className={styles.imageEmpty}>
          <CloseIcon />
        </div>
      )}
      {images.length > 1 ? (
        <div className={styles.galleryNav}>
          <button
            type="button"
            className={styles.iconBtn}
            onClick={() => setImageIndex((prev) => (prev - 1 + images.length) % images.length)}
            aria-label="Предыдущее изображение"
          >
            <LeftArrowIcon />
          </button>
          <span>
            {safeIndex + 1} / {images.length}
          </span>
          <button
            type="button"
            className={styles.iconBtn}
            onClick={() => setImageIndex((prev) => (prev + 1) % images.length)}
            aria-label="Следующее изображение"
          >
            <RightArrowIcon />
          </button>
        </div>
      ) : null}
    </div>
  )
}

export function ProductDetailsView({
  product,
  cart,
  loading,
  onIncrease,
  onDecrease,
}: ProductDetailsViewProps) {
  const cartItem = useMemo(
    () => cart?.items.find((item) => item.product.id === product?.id) ?? null,
    [cart, product?.id],
  )

  if (loading) {
    return (
      <section className={styles.section} aria-busy="true">
        <div className={styles.skeleton}>
          <SkeletonBlock height={200} />
          <SkeletonBlock height={20} width="60%" />
          <SkeletonBlock height={14} width="100%" />
          <SkeletonBlock height={14} width="80%" />
        </div>
      </section>
    )
  }

  if (!product) {
    return (
      <section className={styles.section}>
        <div className={styles.body}>
        </div>
      </section>
    )
  }

  const quantity = cartItem?.quantity ?? 0
  const atMax = product.count <= 0 || quantity >= product.count

  return (
    <section className={styles.section}>
      <header className={styles.header}>
        <h2>{product.name}</h2>
      </header>

      <div className={styles.body}>
        <ProductImageGallery key={product.id} product={product} />

        <div className={styles.content}>
          <p>{product.description ?? ''}</p>
          <div className={styles.meta}>
            <strong>{formatPrice(product.price)}</strong>
            <span>Доступно: {product.count}</span>
          </div>
        </div>

        <div className={styles.cartRow}>
          <button
            type="button"
            className={styles.buttonIcon}
            onClick={() => onDecrease(product.id, quantity)}
            disabled={quantity === 0}
            aria-label="Уменьшить"
          >
            <SubstractIcon />
          </button>
          <span className={styles.count}>{quantity}</span>
          <button
            type="button"
            className={styles.buttonIcon}
            onClick={() => onIncrease(product.id, quantity)}
            disabled={atMax}
            aria-label="Увеличить"
          >
            <AddIcon />
          </button>
          <button
            type="button"
            className={`${styles.deleteButton} ${styles.buttonIcon}`}
            onClick={() => onDecrease(product.id, 0)}
            disabled={quantity === 0}
            aria-label="Убрать"
          >
            <TrashIcon />
          </button>
        </div>
      </div>
    </section>
  )
}
