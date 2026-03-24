from django.contrib import admin
from django import forms

from core.models import Category, Product, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    max_num = 10
    fields = ("image", "file_id", "is_main")
    readonly_fields = ("file_id",)


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ("__all__")
        readonly_fields = ("created_at",)
        widgets = {
            "description": forms.Textarea(attrs={'rows': 5, 'cols': 40}),
        }


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    search_fields = ("name",)
    list_filter = ("category",)
    list_display = ("name", "category", "price", "count")
    readonly_fields = ("created_at",)
    inlines = [ProductImageInline]

    class Media:
        css = {"all": ("css/admin_custom.css",)}


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)
    list_filter = ("parent",)
    list_display = ("name", "parent")

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ("parent", "level")

        return ("level",)

    class Media:
        css = {"all": ("css/admin_custom.css",)}