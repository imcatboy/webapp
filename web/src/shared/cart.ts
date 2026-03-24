import type { Cart, CartItem, Product } from '@/api'

export function lineTotal(price: number, quantity: number): number {
  return Number(price) * quantity
}


export function replaceCartLine(cart: Cart | null, product: Product, quantity: number): Cart {
  const without = cart?.items.filter((item) => item.product.id !== product.id) ?? []
  if (quantity <= 0) {
    const total = without.reduce((sum, item) => sum + item.total, 0)
    return { items: without, total }
  }

  const existing = cart?.items.find((item) => item.product.id === product.id)
  const line: CartItem = {
    id: existing?.id ?? -product.id,
    product,
    quantity,
    total: lineTotal(product.price, quantity),
  }
  const items = [...without, line]
  return {
    items,
    total: items.reduce((sum, item) => sum + item.total, 0),
  }
}
