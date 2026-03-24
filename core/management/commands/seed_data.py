import os
from django.core.management.base import BaseCommand
from django.core.files import File
from core.models import Category, Product, ProductImage


class Command(BaseCommand):
    help = 'Наполняет каталог тестовыми данными для разработки'

    # Структура каталога: категории, подкатегории и товары
    CATALOG_DATA = {
        '📱 Электроника': {
            'subcategories': ['Смартфоны', 'Ноутбуки', 'Планшеты'],
            'products': [
                {'name': 'Подарочная карта Электроника', 'price': 5000, 'count': 100, 'desc': 'Действует 1 год'},
                {'name': 'USB-C Кабель 2м', 'price': 990, 'count': 500, 'desc': 'Быстрая зарядка 100W'},
                {'name': 'PowerBank 20000mAh', 'price': 3990, 'count': 150, 'desc': 'Зарядка для ноутбука'},
            ]
        },
        '👕 Одежда': {
            'subcategories': ['Мужская', 'Женская', 'Детская'],
            'products': [
                {'name': 'Подарочная карта Одежда', 'price': 10000, 'count': 100, 'desc': 'Действует 1 год'},
                {'name': 'Упаковка подарка', 'price': 290, 'count': 1000, 'desc': 'Крафт-бумага + лента'},
            ]
        },
        '🏠 Для дома': {
            'subcategories': ['Кухня', 'Спальня', 'Ванная'],
            'products': []  # Только подкатегории
        },
        '🍔 Еда': {
            'subcategories': [],  # Без подкатегорий
            'products': [
                {'name': 'Пицца Пепперони', 'price': 690, 'count': 50, 'desc': '30см, моцарелла, пепперони'},
                {'name': 'Пицца 4 Сыра', 'price': 750, 'count': 50, 'desc': '30см, сливочный соус'},
                {'name': 'Роллы Филадельфия', 'price': 890, 'count': 30, 'desc': '8 шт, лосось, сливочный сыр'},
                {'name': 'Сет "Вечеринка"', 'price': 2490, 'count': 20, 'desc': '32 шт, ассорти роллов'},
                {'name': 'Напиток 0.5л', 'price': 150, 'count': 200, 'desc': 'Кола/Спрайт/Сок на выбор'},
            ]
        },
    }

    # Детальные товары для подкатегорий
    SUBCATEGORY_PRODUCTS = {
        'Смартфоны': [
            {'name': 'iPhone 15 Pro', 'price': 129990, 'count': 10, 'desc': '256GB, Titanium, A17 Pro'},
            {'name': 'Samsung S24 Ultra', 'price': 119990, 'count': 15, 'desc': '512GB, S-Pen, AI Features'},
            {'name': 'Google Pixel 8 Pro', 'price': 89990, 'count': 20, 'desc': 'Чистый Android, лучшая камера'},
            {'name': 'Xiaomi 14', 'price': 79990, 'count': 25, 'desc': 'Leica optics, Snapdragon 8 Gen 3'},
        ],
        'Ноутбуки': [
            {'name': 'MacBook Air M2', 'price': 109990, 'count': 8, 'desc': '13", 8/256, Midnight'},
            {'name': 'ASUS ROG Zephyrus', 'price': 149990, 'count': 5, 'desc': 'Gaming, RTX 4060, 144Hz'},
            {'name': 'Lenovo ThinkPad X1', 'price': 139990, 'count': 7, 'desc': 'Business, 16GB RAM, SSD 512'},
        ],
        'Планшеты': [
            {'name': 'iPad Pro 11"', 'price': 89990, 'count': 12, 'desc': 'M2 chip, 128GB, WiFi'},
            {'name': 'Samsung Galaxy Tab S9', 'price': 79990, 'count': 10, 'desc': '11", 128GB, S-Pen в комплекте'},
        ],
        'Мужская': [
            {'name': 'Футболка Basic', 'price': 1990, 'count': 100, 'desc': '100% хлопок, 3 цвета'},
            {'name': 'Джинсы Slim Fit', 'price': 4990, 'count': 50, 'desc': 'Классика, стрейч'},
            {'name': 'Кроссовки Urban', 'price': 8990, 'count': 30, 'desc': 'Повседневные, дышащие'},
        ],
        'Женская': [
            {'name': 'Платье Летнее', 'price': 3990, 'count': 40, 'desc': 'Легкое, цветочный принт'},
            {'name': 'Юбка Карандаш', 'price': 2990, 'count': 35, 'desc': 'Офисный стиль'},
            {'name': 'Сумка Leather', 'price': 12990, 'count': 15, 'desc': 'Натуральная кожа, Италия'},
        ],
        'Детская': [
            {'name': 'Комбинезон', 'price': 2490, 'count': 50, 'desc': '0-12 месяцев, хлопок'},
            {'name': 'Игрушка Плюшевая', 'price': 1490, 'count': 100, 'desc': 'Безопасные материалы'},
        ],
        'Кухня': [
            {'name': 'Набор ножей', 'price': 4990, 'count': 20, 'desc': '5 предметов, сталь'},
            {'name': 'Сковорода WOK', 'price': 2990, 'count': 30, 'desc': 'Антипригарное покрытие'},
            {'name': 'Блендер', 'price': 3490, 'count': 25, 'desc': '1000W, стакан в комплекте'},
        ],
        'Спальня': [
            {'name': 'Постельное белье', 'price': 5990, 'count': 15, 'desc': 'Евро, сатин, 100% хлопок'},
            {'name': 'Подушка Memory Foam', 'price': 2490, 'count': 40, 'desc': 'Эффект памяти'},
            {'name': 'Одеяло Всесезонное', 'price': 3990, 'count': 20, 'desc': 'Микрофибра, легкое'},
        ],
        'Ванная': [
            {'name': 'Полотенце набор', 'price': 1990, 'count': 50, 'desc': '3 шт, 100% хлопок'},
            {'name': 'Коврик в ванную', 'price': 990, 'count': 60, 'desc': 'Антискользящий'},
        ],
    }

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🚀 Начинаем наполнение каталога...'))

        # Очищаем старые данные (опционально)
        self._cleanup()

        # Создаем категории и товары
        for category_name, data in self.CATALOG_DATA.items():
            # Создаем корневую категорию (level=0)
            root_category = self._create_category(category_name, parent=None)

            # Создаем товары в корневой категории (для гибридного режима)
            for product_data in data.get('products', []):
                self._create_product(product_data, category=root_category)

            # Создаем подкатегории (level=1)
            for subcategory_name in data.get('subcategories', []):
                subcategory = self._create_category(subcategory_name, parent=root_category)

                # Создаем товары в подкатегории
                if subcategory_name in self.SUBCATEGORY_PRODUCTS:
                    for product_data in self.SUBCATEGORY_PRODUCTS[subcategory_name]:
                        self._create_product(product_data, category=subcategory)

        self.stdout.write(self.style.SUCCESS('✅ Каталог успешно наполнен!'))
        self._print_summary()

    def _cleanup(self):
        """Очищает старые данные каталога"""
        ProductImage.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write('🧹 Старые данные очищены')

    def _create_category(self, name, parent=None):
        """Создает категорию с проверкой уровня вложенности"""
        try:
            category = Category.objects.create(name=name, parent=parent)
            level = parent.level + 1 if parent else 0
            self.stdout.write(f'  📂 {"  " * level}+ {name} (level={level})')
            return category
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  ❌ Ошибка создания категории {name}: {e}'))
            return None

    def _create_product(self, data, category):
        """Создает товар с изображениями"""
        try:
            product = Product.objects.create(
                name=data['name'],
                description=data.get('desc', ''),
                price=data['price'],
                count=data['count'],
                category=category,
                is_active=True
            )

            self.stdout.write(f'    💰 + {product.name} — {product.price} ₽')
            return product
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'    ❌ Ошибка создания товара {data["name"]}: {e}'))
            return None

    def _print_summary(self):
        """Выводит статистику наполнения"""
        categories_count = Category.objects.count()
        products_count = Product.objects.count()
        images_count = ProductImage.objects.count()

        self.stdout.write(self.style.HTTP_INFO('\n📊 Статистика:'))
        self.stdout.write(f'  Категорий: {categories_count}')
        self.stdout.write(f'  Товаров: {products_count}')
        self.stdout.write(f'  Изображений: {images_count}')
        
        # Вывод структуры
        self.stdout.write(self.style.HTTP_INFO('\n📁 Структура каталога:'))
        for cat in Category.objects.filter(parent__isnull=True):
            self._print_category_tree(cat, level=0)

    def _print_category_tree(self, category, level=0):
        """Рекурсивно выводит дерево категорий"""
        indent = "  " * level
        products_count = Product.objects.filter(category=category).count()
        self.stdout.write(f'{indent}📂 {category.name} (товаров: {products_count})')
        
        for child in category.category_set.all():  # related_name по умолчанию
            self._print_category_tree(child, level + 1)