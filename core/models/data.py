from django_better_admin_arrayfield.models.fields import ArrayField
from django.db import models


class NewsStatus(models.TextChoices):
    DRAFT = "draft"
    COMPLETED = "completed"
    PUBLISHED = "published"


class FAQ(models.Model):
    question = models.CharField(max_length=255, verbose_name="Вопрос")
    answer = models.CharField(max_length=1024, verbose_name="Ответ")
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    def __str__(self):
        return self.question

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "FAQ"


class News(models.Model):
    text = models.CharField(max_length=1024, verbose_name="Текст")
    status = models.CharField(
        max_length=20,
        choices=NewsStatus.choices,
        default=NewsStatus.DRAFT,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    image = models.ImageField(
        upload_to="media/news/", null=True, blank=True, verbose_name="Изображение"
    )
    file_id = models.CharField(max_length=255, null=True, blank=True, verbose_name="ID в Telegram")
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="Дата отправки")
    sent_count = models.IntegerField(default=0, verbose_name="Количество отправленных сообщений")
    error_count = models.IntegerField(default=0, verbose_name="Количество ошибок при отправке")

    def __str__(self):
        return f"Рассылка {self.id}"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"


class BotSettings(models.Model):
    admin_chat_id = models.BigIntegerField(verbose_name="ID чата администраторов")
    required_group_ids = ArrayField(
        models.BigIntegerField(), default=list, verbose_name="ID чатов с подпиской"
    )
    template_image_id = models.CharField(
        max_length=255, null=True, blank=True, verbose_name="ID шаблона изображения"
    )

    def __str__(self):
        return "Настройки бота"

    class Meta:
        verbose_name = "Настройки бота"
        verbose_name_plural = "Настройки бота"

    def save(self, *args, **kwargs):
        if not self.pk and BotSettings.objects.exists():
            raise ValueError("Only one instance of BotSettings can exist")

        return super().save(*args, **kwargs)

    async def asave(self, *args, **kwargs):
        if not self.pk and await BotSettings.objects.aexists():
            raise ValueError("Only one instance of BotSettings can exist")

        return await super().asave(*args, **kwargs)

    @classmethod
    async def get_solo_async(cls):
        obj, _ = await cls.objects.aget_or_create(
            pk=1, defaults={"admin_chat_id": 0, "required_group_ids": []}
        )
        return obj

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(
            pk=1, defaults={"admin_chat_id": 0, "required_group_ids": []}
        )
        return obj
