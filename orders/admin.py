from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_amount", "payment_method", "status", "created_at")
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("user__username", "user__email", "transaction_id", "id")
    readonly_fields = ("created_at", "updated_at")
    filter_horizontal = ("books",)
    
    fieldsets = (
        ("Order Information", {
            "fields": ("user", "books", "total_amount")
        }),
        ("Payment", {
            "fields": ("payment_method", "status", "transaction_id", "receipt")
        }),
        ("Additional", {
            "fields": ("notes",)
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at")
        }),
    )
