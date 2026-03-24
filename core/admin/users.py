import openpyxl

from nested_admin.nested import NestedModelAdmin, NestedTabularInline
from openpyxl.styles import Font, Alignment, Border, Side
from django.db.models import F, Sum
from django.contrib import admin
from django.http import HttpResponse
from datetime import datetime

from core.models.users import Order, OrderItem, TelegramUser, OrderStatus


class OrderItemInline(NestedTabularInline):
    model = OrderItem
    fields = ("get_product_name", "price", "quantity")
    readonly_fields = ("get_product_name", "price", "quantity")
    has_add_permission = lambda self, request, obj: False
    has_delete_permission = lambda self, request, obj: False
    has_change_permission = lambda self, request, obj: False

    @admin.display(description="Товар")
    def get_product_name(self, obj):
        return obj.product.name

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("product")


class OrderInline(NestedTabularInline):
    model = Order
    inlines = [OrderItemInline]
    fields = ("status", "created_at", "order_sum")
    readonly_fields = ("status", "created_at", "order_sum", "full_name", "address")
    has_add_permission = lambda self, request, obj: False
    has_delete_permission = lambda self, request, obj: False
    has_change_permission = lambda self, request, obj: False

    @admin.display(description="Сумма заказа")
    def order_sum(self, obj):
        if not obj.id:
            return "0 руб."

        result = obj.orderitem_set.aggregate(total=Sum(F("price") * F("quantity")))[
            "total"
        ]
        return f"{result or 0} руб."


@admin.register(TelegramUser)
class TelegramUserAdmin(NestedModelAdmin):
    inlines = [OrderInline]
    search_fields = ("username",)
    readonly_fields = ("orders_count", "total_spent", "created_at")
    list_display = ("username", "orders_count", "total_spent")

    @admin.display(description="Всего заказов")
    def orders_count(self, obj):
        return obj.order_set.count()

    @admin.display(description="Общая сумма покупок")
    def total_spent(self, obj):
        result = obj.order_set.aggregate(
            total=Sum(F("orderitem__price") * F("orderitem__quantity"))
        )["total"]
        return f"{result or 0} руб."

    def get_inlines(self, request, obj):
        if obj is None:
            return []

        return super().get_inlines(request, obj)

    class Media:
        css = {"all": ("css/admin_custom.css",)}


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [OrderItemInline]
    list_filter = ("status",)
    readonly_fields = ("user", "created_at", "full_name", "address")
    list_display = ("user", "full_name", "status", "created_at", "order_sum")
    search_fields = ("user__username", "full_name", "address")
    actions = ("export_paid_orders_to_excel",)
    has_add_permission = lambda self, request: False
    has_delete_permission = lambda self, request, obj=None: False

    @admin.display(description="Сумма заказа")
    def order_sum(self, obj):
        if not obj.id:
            return "0 руб."

        result = obj.orderitem_set.aggregate(total=Sum(F("price") * F("quantity")))[
            "total"
        ]
        return f"{result or 0} руб."

    @admin.action(
        description="Экспорт оплаченных заказов в Excel",
    )
    def export_paid_orders_to_excel(self, request, queryset):
        paid_orders = queryset.exclude(status=OrderStatus.PENDING).prefetch_related(
            "orderitem_set__product", "user"
        )

        if not paid_orders.exists():
            self.message_user(
                request, "Нет оплаченных заказов для экспорта", level="warning"
            )
            return None

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Оплаченные заказы"

        header_font = Font(bold=True, size=12)
        header_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        headers = [
            "ID заказа",
            "Дата",
            "Клиент",
            "Telegram ID",
            "Телефон",
            "Адрес",
            "Товар",
            "Кол-во",
            "Цена за шт",
            "Сумма",
            "Статус",
        ]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border

        row_num = 2
        for order in paid_orders:
            items = order.orderitem_set.all()

            for idx, item in enumerate(items):
                ws.cell(row=row_num, column=1, value=order.id).border = thin_border
                ws.cell(
                    row=row_num,
                    column=2,
                    value=order.created_at.strftime("%Y-%m-%d %H:%M"),
                ).border = thin_border
                ws.cell(row=row_num, column=3, value=str(order.user)).border = (
                    thin_border
                )
                ws.cell(row=row_num, column=4, value=order.user.telegram_id).border = (
                    thin_border
                )
                ws.cell(row=row_num, column=5, value=order.user.phone_number or "").border = (
                    thin_border
                )
                ws.cell(row=row_num, column=6, value=order.address or "").border = (
                    thin_border
                )
                ws.cell(row=row_num, column=7, value=item.product.name).border = (
                    thin_border
                )
                ws.cell(row=row_num, column=8, value=item.quantity).border = thin_border
                ws.cell(row=row_num, column=9, value=float(item.price)).border = (
                    thin_border
                )
                ws.cell(
                    row=row_num, column=10, value=float(item.quantity * item.price)
                ).border = thin_border
                ws.cell(
                    row=row_num, column=11, value=order.get_status_display()
                ).border = thin_border

                if idx == 0 and len(items) > 1:
                    pass

                row_num += 1

        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        response = HttpResponse(
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        filename = f'paid_orders_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        wb.save(response)
        self.message_user(request, f"Экспортировано {paid_orders.count()} заказов")
        return response

    class Media:
        css = {"all": ("css/admin_custom.css",)}
