from core.models.products import Product


class DomainError(Exception): ...


class NotEnoughStockError(DomainError):
    def __init__(self, product: Product, quantity: int):
        self.product = product
        self.quantity = quantity
        super().__init__(f"Not enough stock for product: {product.name}. Available: {product.count}, Requested: {quantity}")