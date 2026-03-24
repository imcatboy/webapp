import type { CategoryTreeNode } from '@/api'

function findNameInTree(nodes: CategoryTreeNode[], id: number): string | null {
  for (const node of nodes) {
    if (node.id === id) {
      return node.name
    }
    const nested = findNameInTree(node.children, id)
    if (nested) {
      return nested
    }
  }
  return null
}

export function findCategoryLabel(nodes: CategoryTreeNode[], id: number | null): string {
  if (id === null) {
    return 'Все категории'
  }
  return findNameInTree(nodes, id) ?? 'Категория'
}
