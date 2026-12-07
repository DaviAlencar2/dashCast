from django.contrib import admin

from .models import Assinatura


@admin.register(Assinatura)
class AssinaturaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "canal", "status")
    list_filter = ("status",)
