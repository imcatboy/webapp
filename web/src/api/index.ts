export * from './types'

import type {
  AddToCartRequest,
  Cart,
  Category,
  CategoryTreeNode,
  CreateOrderRequest,
  Order,
  Product,
  RemoveFromCartRequest,
} from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api'
const TELEGRAM_INIT_DATA_HEADER = 'X-Telegram-Init-Data'

interface RequestOptions {
  method?: 'GET' | 'POST' | 'DELETE'
  query?: Record<string, string | number | undefined>
  body?: unknown
  initData?: string
}

class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function buildUrl(path: string, query?: RequestOptions['query']) {
  const url = new URL(`${API_BASE_URL}${path}`, window.location.origin)
  if (!query) {
    return url.toString()
  }

  Object.entries(query).forEach(([key, value]) => {
    if (value === undefined || value === '') {
      return
    }

    url.searchParams.set(key, String(value))
  })
  return url.toString()
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', query, body, initData } = options
  const response = await fetch(buildUrl(path, query), {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(initData ? { [TELEGRAM_INIT_DATA_HEADER]: initData } : {}),
    },
    credentials: 'include',
    ...(body ? { body: JSON.stringify(body) } : {}),
  })

  if (!response.ok) {
    let message = 'Request failed'
    try {
      const data = (await response.json()) as {
        detail?: string
        details?: string
        error?: string
      }
      message = data.details ?? data.detail ?? data.error ?? message
    } catch {
      // Fallback to default message for non-json responses.
    }
    throw new ApiError(response.status, message)
  }

  if (response.status === 204) {
    return undefined as T
  }

  return (await response.json()) as T
}

export interface ListQuery {
  offset?: number
  limit?: number
}

export const apiClient = {
  getCategories(initData: string, params?: ListQuery & { parentCategoryId?: number }) {
    return request<Category[]>('/categories', {
      initData,
      query: {
        parent_category_id: params?.parentCategoryId,
        offset: params?.offset,
        limit: params?.limit,
      },
    })
  },
  getCategoryTree(initData: string) {
    return request<CategoryTreeNode[]>('/categories/tree', { initData })
  },
  getProducts(initData: string, params?: ListQuery & { categoryId?: number; search?: string }) {
    return request<Product[]>('/products', {
      initData,
      query: {
        category_id: params?.categoryId,
        search: params?.search,
        offset: params?.offset,
        limit: params?.limit,
      },
    })
  },
  getProduct(initData: string, productId: number) {
    return request<Product>(`/products/${productId}`, { initData })
  },
  getCart(initData: string) {
    return request<Cart>('/cart', { initData })
  },
  addToCart(initData: string, payload: AddToCartRequest) {
    return request<void>('/cart/add', {
      initData,
      method: 'POST',
      body: payload,
    })
  },
  removeFromCart(initData: string, payload: RemoveFromCartRequest) {
    return request<void>('/cart/remove', {
      initData,
      method: 'DELETE',
      body: payload,
    })
  },
  clearCart(initData: string) {
    return request<void>('/cart/clear', {
      initData,
      method: 'DELETE',
    })
  },
  getOrders(initData: string) {
    return request<Order[]>('/orders', { initData })
  },
  getOrder(initData: string, orderId: number) {
    return request<Order>(`/orders/${orderId}`, { initData })
  },
  createOrder(initData: string, payload: CreateOrderRequest) {
    return request<Order>('/orders/create', {
      initData,
      method: 'POST',
      body: payload,
    })
  },
}

export { ApiError }