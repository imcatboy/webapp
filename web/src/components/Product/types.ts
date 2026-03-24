import type { Product } from '@/api'

export interface ProductProps {
  product: Product
  cartQuantity?: number
  onAddToCart: (productId: number) => void
  onIncreaseQuantity?: (productId: number, quantity: number) => void
  onDecreaseQuantity?: (productId: number, quantity: number) => void
  onOpenDetails?: (productId: number) => void
  isBusy?: boolean
}
