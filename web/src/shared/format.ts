export function formatPrice(value: number) {
  return new Intl.NumberFormat('ru-RU', {
    style: 'currency',
    currency: 'RUB',
    maximumFractionDigits: 0,
  }).format(value)
}

export function orderStatusLabel(status: string) {
  const mapping: Record<string, string> = {
    pending: 'В обработке',
    confirmed: 'Подтвержден',
    shipped: 'Передан в доставку',
    delivered: 'Доставлен',
    cancelled: 'Отменен',
  }
  return mapping[status] ?? status
}
