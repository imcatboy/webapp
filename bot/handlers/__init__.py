from .users import users_router
from .admin import admin_router
from .products import products_router
from .orders import orders_router
from .cart import cart_router


user_routers = [
    products_router,
    orders_router,
    cart_router,
    users_router,
]

admin_routers = [
    admin_router,
]