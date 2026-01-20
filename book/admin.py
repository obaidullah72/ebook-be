from django.contrib import admin

from .models import Category, Book


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "status", "price", "category", "created_at")
    list_filter = ("status", "category")
    search_fields = ("title", "slug", "author")
    prepopulated_fields = {"slug": ("title",)}
