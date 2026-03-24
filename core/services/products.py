from typing import Dict, List, Optional

from core.models.products import Category, Product, ProductImage
from core.schemas import CategoryTreeNodeSchema


async def get_categories(parent_category_id: Optional[int] = None, level: Optional[int] = None, offset: Optional[int] = None, limit: Optional[int] = None) -> List[Category]:
    query = Category.objects.select_related('parent')

    if parent_category_id:
        query = query.filter(parent_id=parent_category_id)

    if level:
        query = query.filter(level=level)

    if offset and limit:
        query = query[offset:offset+limit]
    
    return [category async for category in query]

async def get_products(category_id: Optional[int] = None, search: Optional[str] = None, offset: Optional[int] = None, limit: Optional[int] = None) -> List[Product]:
    query = Product.objects.prefetch_related('images').filter(is_active=True)

    if category_id:
        query = query.filter(category_id=category_id)

    if search:
        query = query.filter(name__icontains=search)

    if offset and limit:
        query = query[offset:offset+limit]
    
    return [product async for product in query]

async def get_category_path(category: Category) -> List[Category]:
    path = [category]

    while category.parent_id:
        category = await get_category_by_id(category.parent_id)
        path.append(category)
    
    return list(reversed(path))

async def get_category_by_id(category_id: int) -> Category:
    return await Category.objects.aget(id=category_id)

async def get_product_by_id(product_id: int) -> Product:
    return await Product.objects.select_related('category').prefetch_related('images').aget(id=product_id, is_active=True)

async def get_product_images_count(product: Product) -> int:
    return await ProductImage.objects.filter(product=product).acount()

async def get_product_images_by_id(product_id: int) -> List[ProductImage]:
    return [image async for image in ProductImage.objects.filter(product_id=product_id)]


async def get_categories_tree() -> List[Category]:
    return [category async for category in Category.objects.select_related("parent").order_by("level", "id")]


def build_category_tree_nodes(categories: List[Category]) -> List[CategoryTreeNodeSchema]:
    category_map: Dict[int, CategoryTreeNodeSchema] = {}

    for category in categories:
        category_map[category.id] = CategoryTreeNodeSchema(
            id=category.id,
            name=category.name,
            level=category.level,
            children=[]
        )

    roots: List[CategoryTreeNodeSchema] = []

    for category in categories:
        node = category_map[category.id]

        if category.parent_id:
            parent_node = category_map.get(category.parent_id)
            
            if parent_node:
                parent_node.children.append(node)
            else:
                roots.append(node)
        else:
            roots.append(node)

    return roots