import redis

from django_better_admin_arrayfield.admin.mixins import DynamicArrayMixin
from django.shortcuts import redirect
from django.utils import timezone
from django.contrib import admin
from django.urls import reverse
from django import forms

from core.models import BotSettings, News, NewsStatus, FAQ
from core.schemas import NewsBroadcastSchema
from django.conf import settings


@admin.register(BotSettings)
class BotSettingsAdmin(admin.ModelAdmin, DynamicArrayMixin):
    readonly_fields = ("template_image_id",)

    def has_add_permission(self, request):
        if BotSettings.get_solo():
            return False

        return super().has_add_permission(request)

    def changelist_view(self, request, extra_context=None):
        obj = BotSettings.get_solo()

        if obj:
            return redirect(reverse("admin:core_botsettings_change", args=[obj.pk]))

        return super().changelist_view(request, extra_context)


class NewsForm(forms.ModelForm):
    class Meta:
        model = News
        fields = "__all__"
        widgets = {
            "text": forms.Textarea(attrs={"rows": 5, "cols": 40}),
        }


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    form = NewsForm
    list_display = ("text", "status", "created_at", "sent_at")
    list_filter = ("status",)
    search_fields = ("text",)
    readonly_fields = ("created_at", "sent_at", "sent_count", "error_count", "file_id")
    actions = ("start_broadcast",)

    def has_change_permission(self, request, obj=None):
        if obj is None:
            return True

        if obj.status == NewsStatus.PUBLISHED:
            return False

        return super().has_change_permission(request, obj)

    @admin.action(
        description="Запустить рассылку готовых новостей",
        permissions=['change'],
    )
    def start_broadcast(self, request, queryset):
        r = redis.from_url(settings.REDIS_URL)
        news_list = queryset.filter(status=NewsStatus.COMPLETED)

        if news_list.count() == 0:
            self.message_user(request, "Нет готовых новостей для рассылки")
            return

        for news in news_list:
            news.status = NewsStatus.PUBLISHED
            news.sent_at = timezone.now()
            news.save()
            r.publish(
                "news_broadcast", NewsBroadcastSchema(news_id=news.id).model_dump_json()
            )

        self.message_user(request, f"Запущено {news_list.count()} рассылок")

    class Media:
        css = {"all": ("css/admin_custom.css",)}


class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = "__all__"
        widgets = {
            "answer": forms.Textarea(attrs={"rows": 5, "cols": 40}),
        }


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    form = FAQForm
    list_display = ("question", "is_active")
    list_filter = ("is_active",)
    search_fields = ("question", "answer")

    class Media:
        css = {"all": ("css/admin_custom.css",)}
