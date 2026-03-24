import { useCallback, useEffect, useMemo, useState } from 'react'
import {
  apiClient,
  ApiError,
  type Cart,
  type CategoryTreeNode,
  type Order,
  type Product,
} from '@/api'
import {
  CartView,
  CatalogView,
  CheckoutView,
  OrderDetailsView,
  OrdersView,
  ProductDetailsView,
} from '@/features'
import { useTelegram, useTelegramBackButton, useTelegramMainButton } from '@/hooks/telegram'
import { replaceCartLine } from '@/shared/cart'
import styles from './App.module.scss'
import { CartIcon, DiamondIcon, ShoppingBagIcon } from './assets'

type View = 'catalog' | 'product' | 'cart' | 'checkout' | 'orders' | 'order'

function App() {
  const [view, setView] = useState<View>('catalog')
  const [history, setHistory] = useState<View[]>([])
  const [categoryTree, setCategoryTree] = useState<CategoryTreeNode[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [selectedCategoryId, setSelectedCategoryId] = useState<number | null>(null)
  const [search, setSearch] = useState('')
  const [cart, setCart] = useState<Cart | null>(null)
  const [orders, setOrders] = useState<Order[]>([])
  const [loadingCatalog, setLoadingCatalog] = useState(false)
  const [loadingCart, setLoadingCart] = useState(false)
  const [loadingOrders, setLoadingOrders] = useState(false)
  const [loadingProduct, setLoadingProduct] = useState(false)
  const [loadingOrder, setLoadingOrder] = useState(false)
  const [submittingOrder, setSubmittingOrder] = useState(false)
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null)
  const [selectedOrder, setSelectedOrder] = useState<Order | null>(null)
  const [fullName, setFullName] = useState('')
  const [address, setAddress] = useState('')
  const [error, setError] = useState<string | null>(null)

  const { initData } = useTelegram()

  const navigate = useCallback(
    (nextView: View) => {
      if (nextView === view) {
        return
      }
      setHistory((prev) => [...prev, view])
      setView(nextView)
    },
    [view],
  )

  const goToTab = useCallback((nextView: View) => {
    setHistory([])
    setView(nextView)
  }, [])

  const goBack = useCallback(() => {
    setHistory((prev) => {
      if (prev.length === 0) {
        return prev
      }
      const cloned = [...prev]
      const previous = cloned.pop()
      if (previous) {
        setView(previous)
      }
      return cloned
    })
  }, [])

  useTelegramBackButton(history.length > 0, goBack)

  const handleError = useCallback((unknownError: unknown) => {
    if (unknownError instanceof ApiError) {
      setError(unknownError.message)
      return
    }
    setError('Ошибка запроса')
  }, [])

  const loadCategoryTree = useCallback(async () => {
    try {
      const response = await apiClient.getCategoryTree(initData)
      setCategoryTree(response)
    } catch (unknownError) {
      handleError(unknownError)
    }
  }, [handleError, initData])

  const loadProducts = useCallback(async () => {
    setLoadingCatalog(true)
    try {
      const response = await apiClient.getProducts(initData, {
        categoryId: selectedCategoryId ?? undefined,
        search: search || undefined,
      })
      setProducts(response)
    } catch (unknownError) {
      handleError(unknownError)
    } finally {
      setLoadingCatalog(false)
    }
  }, [handleError, initData, search, selectedCategoryId])

  const loadCart = useCallback(
    async (options?: { silent?: boolean }) => {
      if (!options?.silent) {
        setLoadingCart(true)
      }
      try {
        const response = await apiClient.getCart(initData)
        setCart(response)
      } catch (unknownError) {
        handleError(unknownError)
      } finally {
        if (!options?.silent) {
          setLoadingCart(false)
        }
      }
    },
    [handleError, initData],
  )

  const loadOrders = useCallback(async () => {
    setLoadingOrders(true)
    try {
      const response = await apiClient.getOrders(initData)
      setOrders(response)
    } catch (unknownError) {
      handleError(unknownError)
    } finally {
      setLoadingOrders(false)
    }
  }, [handleError, initData])

  const loadProduct = useCallback(
    async (productId: number) => {
      setLoadingProduct(true)
      try {
        const response = await apiClient.getProduct(initData, productId)
        setSelectedProduct(response)
      } catch (unknownError) {
        handleError(unknownError)
      } finally {
        setLoadingProduct(false)
      }
    },
    [handleError, initData],
  )

  const loadOrder = useCallback(
    async (orderId: number) => {
      setLoadingOrder(true)
      try {
        const response = await apiClient.getOrder(initData, orderId)
        setSelectedOrder(response)
      } catch (unknownError) {
        handleError(unknownError)
      } finally {
        setLoadingOrder(false)
      }
    },
    [handleError, initData],
  )

  useEffect(() => {
    void loadCategoryTree()
  }, [loadCategoryTree])

  useEffect(() => {
    const timeout = window.setTimeout(() => {
      void loadProducts()
    }, 250)
    return () => window.clearTimeout(timeout)
  }, [loadProducts])

  useEffect(() => {
    void loadCart()
    void loadOrders()
  }, [loadCart, loadOrders])

  const resolveProduct = useCallback(
    (productId: number): Product | undefined =>
      products.find((p) => p.id === productId) ??
      (selectedProduct?.id === productId ? selectedProduct : undefined) ??
      cart?.items.find((item) => item.product.id === productId)?.product,
    [products, selectedProduct, cart],
  )

  const addToCart = useCallback(
    async (productId: number) => {
      const product = resolveProduct(productId)
      if (!product) {
        return
      }
      const current = cart?.items.find((item) => item.product.id === productId)?.quantity ?? 0
      const next = Math.min(current + 1, product.count)
      if (next === current) {
        return
      }
      const snapshot = cart
      setCart((prev) => replaceCartLine(prev, product, next))
      try {
        await apiClient.addToCart(initData, { product_id: productId, quantity: next })
        await loadCart({ silent: true })
      } catch (unknownError) {
        setCart(snapshot ?? null)
        handleError(unknownError)
      }
    },
    [cart, handleError, initData, loadCart, resolveProduct],
  )

  const openProductDetails = useCallback(
    async (productId: number) => {
      navigate('product')
      await loadProduct(productId)
    },
    [loadProduct, navigate],
  )

  const openOrderDetails = useCallback(
    async (orderId: number) => {
      navigate('order')
      await loadOrder(orderId)
    },
    [loadOrder, navigate],
  )

  const increaseQuantity = useCallback(
    async (productId: number, quantity: number) => {
      const product = resolveProduct(productId)
      if (!product) {
        return
      }
      const next = Math.min(quantity + 1, product.count)
      if (next === quantity) {
        return
      }
      const snapshot = cart
      setCart((prev) => replaceCartLine(prev, product, next))
      try {
        await apiClient.addToCart(initData, { product_id: productId, quantity: next })
        await loadCart({ silent: true })
      } catch (unknownError) {
        setCart(snapshot ?? null)
        handleError(unknownError)
      }
    },
    [cart, handleError, initData, loadCart, resolveProduct],
  )

  const decreaseQuantity = useCallback(
    async (productId: number, quantity: number) => {
      const product = resolveProduct(productId)
      if (!product) {
        return
      }
      const snapshot = cart
      const next = quantity - 1
      if (next <= 0) {
        setCart((prev) => replaceCartLine(prev, product, 0))
        try {
          await apiClient.removeFromCart(initData, { product_id: productId })
          await loadCart({ silent: true })
        } catch (unknownError) {
          setCart(snapshot ?? null)
          handleError(unknownError)
        }
      } else {
        setCart((prev) => replaceCartLine(prev, product, next))
        try {
          await apiClient.addToCart(initData, { product_id: productId, quantity: next })
          await loadCart({ silent: true })
        } catch (unknownError) {
          setCart(snapshot ?? null)
          handleError(unknownError)
        }
      }
    },
    [cart, handleError, initData, loadCart, resolveProduct],
  )

  const removeFromCart = useCallback(
    async (productId: number) => {
      const product = resolveProduct(productId)
      if (!product) {
        return
      }
      const snapshot = cart
      setCart((prev) => replaceCartLine(prev, product, 0))
      try {
        await apiClient.removeFromCart(initData, { product_id: productId })
        await loadCart({ silent: true })
      } catch (unknownError) {
        setCart(snapshot ?? null)
        handleError(unknownError)
      }
    },
    [cart, handleError, initData, loadCart, resolveProduct],
  )

  const clearCart = useCallback(async () => {
    const snapshot = cart
    setCart({ items: [], total: 0 })
    try {
      await apiClient.clearCart(initData)
      await loadCart({ silent: true })
    } catch (unknownError) {
      setCart(snapshot ?? null)
      handleError(unknownError)
    }
  }, [cart, handleError, initData, loadCart])

  const submitOrder = useCallback(async () => {
    if (!fullName.trim() || !address.trim()) {
      setError('Заполните ФИО и адрес')
      return
    }

    setSubmittingOrder(true)
    try {
      await apiClient.createOrder(initData, { full_name: fullName.trim(), address: address.trim() })
      setFullName('')
      setAddress('')
      await Promise.all([loadCart({ silent: true }), loadOrders()])
      goToTab('orders')
      setError(null)
    } catch (unknownError) {
      handleError(unknownError)
    } finally {
      setSubmittingOrder(false)
    }
  }, [address, fullName, goToTab, handleError, initData, loadCart, loadOrders])

  const isCheckoutValid = useMemo(
    () => fullName.trim().length > 0 && address.trim().length > 0 && !submittingOrder,
    [address, fullName, submittingOrder],
  )

  const cartHasItems = (cart?.items.length ?? 0) > 0

  const goToCartFromMain = useCallback(() => {
    goToTab('cart')
  }, [goToTab])

  useTelegramMainButton({
    text: view === 'checkout' ? 'Подтвердить заказ' : 'Корзина',
    isVisible: view === 'checkout' || (cartHasItems && view !== 'cart'),
    isEnabled: view === 'checkout' ? isCheckoutValid : true,
    isLoading: submittingOrder && view === 'checkout',
    onClick: () => {
      if (view === 'checkout') {
        void submitOrder()
      } else {
        goToCartFromMain()
      }
    },
  })

  const cartQuantities = useMemo(() => {
    const map = new Map<number, number>()
    cart?.items.forEach((item) => {
      map.set(item.product.id, item.quantity)
    })
    return map
  }, [cart])

  const cartInitialLoading = loadingCart && cart === null

  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={styles.titleRow}>
          <h1 className={styles.title}>Магазин</h1>
        </div>
        <nav className={styles.nav}>
          <button type="button" className={styles.buttonWithIcon} onClick={() => goToTab('catalog')}>
            <span>Каталог</span>
            <ShoppingBagIcon />
          </button>
          <button type="button" className={styles.buttonWithIcon} onClick={() => goToTab('cart')}>
            <span>Корзина</span>
            <CartIcon />
            {cartHasItems && cart ? `${cart.items.length}` : ''}
          </button>
          <button type="button" className={styles.buttonWithIcon} onClick={() => goToTab('orders')}>
            <span>Заказы</span>
            <DiamondIcon />
          </button>
        </nav>
      </header>

      {error ? (
        <div className={styles.error}>
          <span>{error}</span>
          <button type="button" onClick={() => setError(null)}>
            OK
          </button>
        </div>
      ) : null}

      <main className={styles.main}>
        {view === 'catalog' ? (
          <CatalogView
            categoryTree={categoryTree}
            products={products}
            selectedCategoryId={selectedCategoryId}
            search={search}
            productsLoading={loadingCatalog}
            onSelectCategory={setSelectedCategoryId}
            onSearchChange={setSearch}
            onAddToCart={(productId) => void addToCart(productId)}
            onIncreaseQuantity={(productId, quantity) => void increaseQuantity(productId, quantity)}
            onDecreaseQuantity={(productId, quantity) => void decreaseQuantity(productId, quantity)}
            onOpenProduct={(productId) => void openProductDetails(productId)}
            cartQuantities={cartQuantities}
          />
        ) : null}

        {view === 'product' ? (
          <ProductDetailsView
            product={selectedProduct}
            cart={cart}
            loading={loadingProduct}
            onIncrease={(productId, quantity) => void increaseQuantity(productId, quantity)}
            onDecrease={(productId, quantity) => void decreaseQuantity(productId, quantity)}
          />
        ) : null}

        {view === 'cart' ? (
          <CartView
            cart={cart}
            initialLoading={cartInitialLoading}
            onIncrease={(productId, quantity) => void increaseQuantity(productId, quantity)}
            onDecrease={(productId, quantity) => void decreaseQuantity(productId, quantity)}
            onRemove={(productId) => void removeFromCart(productId)}
            onClear={() => void clearCart()}
            onCheckout={() => navigate('checkout')}
          />
        ) : null}

        {view === 'checkout' ? (
          <CheckoutView
            fullName={fullName}
            address={address}
            submitting={submittingOrder}
            onFullNameChange={setFullName}
            onAddressChange={setAddress}
            onSubmit={() => void submitOrder()}
          />
        ) : null}

        {view === 'orders' ? (
          <OrdersView
            orders={orders}
            loading={loadingOrders}
            onOpenOrder={(orderId) => void openOrderDetails(orderId)}
          />
        ) : null}

        {view === 'order' ? <OrderDetailsView order={selectedOrder} loading={loadingOrder} /> : null}
      </main>
    </div>
  )
}

export default App
