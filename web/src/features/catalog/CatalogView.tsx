import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { CategoryTreeNode, Product } from '@/api'
import { SkeletonBlock, Product as ProductCard } from '@/components'
import { findCategoryLabel } from '../../shared/categoryUtils'
import styles from './CatalogView.module.scss'
import { ArrowDownIcon, ArrowUpIcon, BackArrowIcon, NextArrowIcon } from '@/assets'

interface CatalogViewProps {
  categoryTree: CategoryTreeNode[]
  products: Product[]
  selectedCategoryId: number | null
  search: string
  productsLoading: boolean
  onSelectCategory: (categoryId: number | null) => void
  onSearchChange: (value: string) => void
  onAddToCart: (productId: number) => void
  onIncreaseQuantity: (productId: number, quantity: number) => void
  onDecreaseQuantity: (productId: number, quantity: number) => void
  onOpenProduct: (productId: number) => void
  cartQuantities: Map<number, number>
}

export function CatalogView({
  categoryTree,
  products,
  selectedCategoryId,
  search,
  productsLoading,
  onSelectCategory,
  onSearchChange,
  onAddToCart,
  onIncreaseQuantity,
  onDecreaseQuantity,
  onOpenProduct,
  cartQuantities,
}: CatalogViewProps) {
  const [pickerOpen, setPickerOpen] = useState(false)
  const [pickerStack, setPickerStack] = useState<CategoryTreeNode[]>([])
  const categoryWrapRef = useRef<HTMLDivElement>(null)

  const selectedLabel = useMemo(
    () => findCategoryLabel(categoryTree, selectedCategoryId),
    [categoryTree, selectedCategoryId],
  )

  const currentLevelNodes = useMemo(() => {
    if (pickerStack.length === 0) {
      return categoryTree
    }
    return pickerStack[pickerStack.length - 1]?.children ?? []
  }, [categoryTree, pickerStack])

  const closePicker = useCallback(() => {
    setPickerOpen(false)
    setPickerStack([])
  }, [])

  const openPicker = useCallback(() => {
    setPickerOpen(true)
    setPickerStack([])
  }, [])

  useEffect(() => {
    if (!pickerOpen) {
      return undefined
    }
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        closePicker()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [pickerOpen, closePicker])

  useEffect(() => {
    if (!pickerOpen) {
      return undefined
    }
    const onPointerDown = (event: PointerEvent) => {
      const el = categoryWrapRef.current
      if (el && !el.contains(event.target as Node)) {
        closePicker()
      }
    }
    document.addEventListener('pointerdown', onPointerDown)
    return () => document.removeEventListener('pointerdown', onPointerDown)
  }, [pickerOpen, closePicker])

  const handleSelectLeaf = useCallback(
    (id: number | null) => {
      onSelectCategory(id)
      closePicker()
    },
    [closePicker, onSelectCategory],
  )

  const handleDrillDown = useCallback((node: CategoryTreeNode) => {
    setPickerStack((prev) => [...prev, node])
  }, [])

  const handlePickerBack = useCallback(() => {
    setPickerStack((prev) => prev.slice(0, -1))
  }, [])

  return (
    <section className={styles.section}>
      <header className={styles.header}>
        <h2>Каталог</h2>
        <div className={styles.filters}>
          <div ref={categoryWrapRef} className={styles.categoryWrap}>
            <button type="button" className={styles.categoryTrigger} onClick={pickerOpen ? closePicker : openPicker}>
              <span className={styles.categoryTriggerLabel}>{selectedLabel}</span>
              <span className={styles.arrowIcon} aria-hidden>
                {pickerOpen ? <ArrowUpIcon /> : <ArrowDownIcon />}
              </span>
            </button>

            {pickerOpen ? (
              <div className={styles.popover} role="region" aria-label="Категории">
                  {pickerStack.length > 0 ? (
                    <button type="button" className={styles.popoverBack} onClick={handlePickerBack}>
                      <BackArrowIcon /> Назад
                    </button>
                  ) : null}
                  <ul className={styles.popoverList}>
                    {pickerStack.length === 0 ? (
                      <li>
                        <button
                          type="button"
                          className={styles.popoverItem}
                          onClick={() => handleSelectLeaf(null)}
                        >
                          <span>Все категории</span>
                        </button>
                      </li>
                    ) : null}
                    {currentLevelNodes.map((node) => (
                      <li key={node.id}>
                        {node.children.length > 0 ? (
                          <div className={styles.popoverRow}>
                            <button
                              type="button"
                              className={styles.popoverItemSelect}
                              onClick={() => handleSelectLeaf(node.id)}
                            >
                              <span className={styles.popoverItemSelectText}>{node.name}</span>
                            </button>
                            <button
                              type="button"
                              className={styles.popoverItemDrill}
                              onClick={() => handleDrillDown(node)}
                              aria-label={`Подкатегории: ${node.name}`}
                            >
                              <span className={styles.arrowIcon} aria-hidden>
                                <NextArrowIcon />
                              </span>
                            </button>
                          </div>
                        ) : (
                          <button
                            type="button"
                            className={styles.popoverItem}
                            onClick={() => handleSelectLeaf(node.id)}
                          >
                            <span>{node.name}</span>
                          </button>
                        )}
                      </li>
                    ))}
                  </ul>
                </div>
            ) : null}
          </div>
          <input
            className={styles.search}
            type="search"
            value={search}
            placeholder="Поиск"
            onChange={(event) => onSearchChange(event.target.value)}
          />
        </div>
      </header>

      <div className={styles.gridWrap}>
        {productsLoading ? (
          <div className={styles.skeletonGrid} aria-busy="true">
            {Array.from({ length: 6 }).map((_, index) => (
              <div key={index} className={styles.skeletonCard}>
                <SkeletonBlock height={120} />
                <SkeletonBlock height={16} width="70%" />
                <SkeletonBlock height={12} width="100%" />
                <SkeletonBlock height={12} width="90%" />
              </div>
            ))}
          </div>
        ) : products.length === 0 ? (
          <div className={styles.empty}>
            <span>Нет товаров</span>
          </div>
        ) : (
          <div className={styles.grid}>
            {products.map((product) => (
              <ProductCard
                key={product.id}
                product={product}
                cartQuantity={cartQuantities.get(product.id) ?? 0}
                onAddToCart={onAddToCart}
                onIncreaseQuantity={onIncreaseQuantity}
                onDecreaseQuantity={onDecreaseQuantity}
                onOpenDetails={onOpenProduct}
              />
            ))}
          </div>
        )}
      </div>
    </section>
  )
}
