from django.urls import path

from .views import (
    CategoryListView,
    BookListView,
    BookDetailView,
    CategoryAdminListCreateView,
    CategoryAdminDetailView,
    BookAdminListCreateView,
    BookAdminDetailView,
    download_book,
)


urlpatterns = [
    # Public endpoints
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path("books/", BookListView.as_view(), name="book-list"),
    path("books/<int:pk>/", BookDetailView.as_view(), name="book-detail"),
    path("books/<int:pk>/download/", download_book, name="book-download"),

    # Admin CRUD endpoints (role-based via IsAdminUserRole)
    path("admin/categories/", CategoryAdminListCreateView.as_view(), name="admin-category-list-create"),
    path("admin/categories/<int:pk>/", CategoryAdminDetailView.as_view(), name="admin-category-detail"),
    path("admin/books/", BookAdminListCreateView.as_view(), name="admin-book-list-create"),
    path("admin/books/<int:pk>/", BookAdminDetailView.as_view(), name="admin-book-detail"),
]

