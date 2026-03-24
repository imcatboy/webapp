export type OrderStatus = 'pending' | 'confirmed' | 'shipped' | 'delivered' | 'cancelled'

export interface ProductImage {
  id: number
  image: string
}

export interface Category {
  id: number
  name: string
  parent: Category | null
}

export interface CategoryTreeNode {
  id: number
  name: string
  level: number
  children: CategoryTreeNode[]
}

export interface Product {
  id: number
  name: string
  description?: string | null
  price: number
  count: number
  images: ProductImage[]
}


export interface CartItem {
  id: number
  product: Product
  quantity: number
  total: number
}


export interface Cart {
  items: CartItem[]
  total: number
}


export interface OrderItem {
  id: number
  product: Product
  quantity: number
  price: number
  total: number
}


export interface Order {
  id: number
  full_name: string
  address: string
  status: OrderStatus
  items: OrderItem[]
  total: number
}

export interface AddToCartRequest {
  product_id: number
  quantity: number
}

export interface RemoveFromCartRequest {
  product_id: number
}

export interface CreateOrderRequest {
  full_name: string
  address: string
}