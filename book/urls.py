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
    check_book_order_status,
    ReviewListCreateView,
    RecentReviewListView,
    TestimonialListView,
    TestimonialCreateView,
    ReviewStatsAdminView,
    ReviewAdminListView,
    ReviewAdminDetailView,
)


urlpatterns = [
    # Public endpoints
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path("books/", BookListView.as_view(), name="book-list"),
    path("books/<int:pk>/", BookDetailView.as_view(), name="book-detail"),
    path("books/<int:pk>/download/", download_book, name="book-download"),
    path("books/<int:pk>/check-order/", check_book_order_status, name="book-check-order"),
    path("books/<int:book_id>/reviews/", ReviewListCreateView.as_view(), name="book-reviews"),
    path("reviews/recent/", RecentReviewListView.as_view(), name="recent-reviews"),
    path("testimonials/", TestimonialListView.as_view(), name="testimonial-list"),
    path("testimonials/create/", TestimonialCreateView.as_view(), name="testimonial-create"),

    # Admin CRUD endpoints (role-based via IsAdminUserRole)
    path("admin/categories/", CategoryAdminListCreateView.as_view(), name="admin-category-list-create"),
    path("admin/categories/<int:pk>/", CategoryAdminDetailView.as_view(), name="admin-category-detail"),
    path("admin/books/", BookAdminListCreateView.as_view(), name="admin-book-list-create"),
    path("admin/books/<int:pk>/", BookAdminDetailView.as_view(), name="admin-book-detail"),
    # Admin review management
    path("books/admin/reviews/stats/", ReviewStatsAdminView.as_view(), name="admin-review-stats"),
    path("books/admin/reviews/", ReviewAdminListView.as_view(), name="admin-review-list"),
    path("books/admin/reviews/<int:pk>/", ReviewAdminDetailView.as_view(), name="admin-review-detail"),
]

