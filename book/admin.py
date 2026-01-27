from django.contrib import admin

from .models import Category, Book, Review, Testimonial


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


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "book", "user", "rating", "status", "is_approved", "created_at")
    list_filter = ("status", "is_approved", "rating", "created_at")
    search_fields = ("book__title", "user__username", "comment")
    list_editable = ("status", "is_approved",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "user", "rating", "is_featured", "is_approved", "created_at")
    list_filter = ("is_featured", "is_approved", "rating", "created_at")
    search_fields = ("name", "content", "user__username")
    list_editable = ("is_featured", "is_approved")
    readonly_fields = ("created_at", "updated_at")
