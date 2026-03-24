from django.core.validators import MinValueValidator, MaxValueValidator
from django.forms import ValidationError
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название')
    level = models.IntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(3)], verbose_name='Уровень вложенности')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, verbose_name='Родительская категория')

    def clean(self):
        if self.parent:
            self.level = self.parent.level + 1
        else:
            self.level = 0
            
        if self.level > 3:
            raise ValidationError({
                'parent': f'Нельзя создать категорию ниже 3-го уровня. Текущий уровень: {self.level}'
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'


class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name='Название')
    description = models.CharField(max_length=512, verbose_name='Описание', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='Категория')
    count = models.IntegerField(default=0, validators=[MinValueValidator(0)], verbose_name='Количество')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Продукт'
        verbose_name_plural = 'Продукты'


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='Продукт')
    image = models.ImageField(upload_to='media/products/', verbose_name='Изображение')
    file_id = models.CharField(max_length=255, verbose_name='ID в Telegram', null=True, blank=True)
    is_main = models.BooleanField(default=False, verbose_name='Главное изображение')

    def __str__(self):
        return self.product.name

    class Meta:
        verbose_name = 'Изображение продукта'
        verbose_name_plural = 'Изображения продуктов'