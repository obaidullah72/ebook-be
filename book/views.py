from django.db.models import Q, Avg
from django.http import FileResponse, Http404
from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes

from utils.responses import success_response, error_response, created_response
from .models import Category, Book, Review, Testimonial
from .permissions import IsAdminUserRole
from orders.models import Order
from .serializers import (
    CategorySerializer,
    BookListSerializer,
    BookDetailSerializer,
    BookAdminSerializer,
    ReviewSerializer,
    AdminReviewSerializer,
    TestimonialSerializer,
)
from rest_framework.views import APIView

class CategoryListView(generics.ListAPIView):
    """
    GET /api/categories/
    """

    permission_classes = (permissions.AllowAny,)
    serializer_class = CategorySerializer

    def get_queryset(self):
        return Category.objects.filter(is_active=True).order_by("name")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(data=serializer.data, message="Categories retrieved successfully")


class BookListView(generics.ListAPIView):
    """
    GET /api/books/
      - filters: ?category=<id|slug> & ?search=<text> & ?min_price= & ?max_price=
    """

    permission_classes = (permissions.AllowAny,)
    serializer_class = BookListSerializer

    def get_queryset(self):
        # Only show published books from active categories
        qs = Book.objects.select_related("category").filter(
            status=Book.Status.PUBLISHED,
            category__is_active=True
        )

        category = self.request.query_params.get("category")
        if category:
            if str(category).isdigit():
                qs = qs.filter(category_id=int(category), category__is_active=True)
            else:
                qs = qs.filter(category__slug=category, category__is_active=True)

        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(author__icontains=search)
                | Q(description__icontains=search)
            )

        min_price = self.request.query_params.get("min_price")
        if min_price is not None and str(min_price).strip() != "":
            try:
                qs = qs.filter(price__gte=min_price)
            except Exception:
                pass

        max_price = self.request.query_params.get("max_price")
        if max_price is not None and str(max_price).strip() != "":
            try:
                qs = qs.filter(price__lte=max_price)
            except Exception:
                pass

        return qs.order_by("-created_at")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={"request": request})
            paginated = self.get_paginated_response(serializer.data)
            return success_response(
                data={
                    "count": paginated.data["count"],
                    "next": paginated.data["next"],
                    "previous": paginated.data["previous"],
                    "results": paginated.data["results"],
                },
                message="Books retrieved successfully",
            )
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(
            data={
                "count": queryset.count(),
                "next": None,
                "previous": None,
                "results": serializer.data,
            },
            message="Books retrieved successfully",
        )


class BookDetailView(generics.RetrieveAPIView):
    """
    GET /api/books/<id>/
    """

    permission_classes = (permissions.AllowAny,)
    serializer_class = BookDetailSerializer
    queryset = Book.objects.select_related("category").filter(
        status=Book.Status.PUBLISHED,
        category__is_active=True
    )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={"request": request})
        return success_response(data=serializer.data, message="Book retrieved successfully")


class CategoryAdminListCreateView(generics.ListCreateAPIView):
    """
    Admin CRUD endpoint for categories.

    GET  /api/admin/categories/   -> list all categories (active + inactive)
    POST /api/admin/categories/   -> create category
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = CategorySerializer
    queryset = Category.objects.all().order_by("name")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(data=serializer.data, message="Categories retrieved successfully")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return success_response(data=serializer.data, message="Category created successfully")


class CategoryAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Admin retrieve/update/delete endpoint for a single category.

    GET    /api/admin/categories/<id>/
    PUT    /api/admin/categories/<id>/
    PATCH  /api/admin/categories/<id>/
    DELETE /api/admin/categories/<id>/
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = CategorySerializer
    queryset = Category.objects.all()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={"request": request})
        return success_response(data=serializer.data, message="Category retrieved successfully")

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial, context={"request": request})
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(data=serializer.data, message="Category updated successfully")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(data=None, message="Category deleted successfully")


class BookAdminListCreateView(generics.ListCreateAPIView):
    """
    Admin CRUD endpoint for books.

    GET  /api/admin/books/   -> list all books (any status)
    POST /api/admin/books/   -> create book
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = BookAdminSerializer
    queryset = Book.objects.select_related("category").all()

    def get_queryset(self):
        queryset = super().get_queryset()
        # Get ordering parameter from query string
        ordering = self.request.query_params.get("ordering", "-created_at")
        # Validate ordering field to prevent SQL injection
        allowed_orderings = [
            "id", "-id",
            "created_at", "-created_at",
            "title", "-title",
            "price", "-price",
            "author", "-author",
            "status", "-status",
        ]
        if ordering in allowed_orderings:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by("id")  # Default: ID ascending
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={"request": request})
            paginated_response = self.get_paginated_response(serializer.data)
            return success_response(
                data={
                    "count": paginated_response.data["count"],
                    "next": paginated_response.data["next"],
                    "previous": paginated_response.data["previous"],
                    "results": paginated_response.data["results"],
                },
                message="Books retrieved successfully",
            )
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(
            data={
                "count": queryset.count(),
                "next": None,
                "previous": None,
                "results": serializer.data,
            },
            message="Books retrieved successfully",
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return success_response(data=serializer.data, message="Book created successfully")


class BookAdminDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Admin retrieve/update/delete endpoint for a single book.

    GET    /api/admin/books/<id>/
    PUT    /api/admin/books/<id>/
    PATCH  /api/admin/books/<id>/
    DELETE /api/admin/books/<id>/
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = BookAdminSerializer
    queryset = Book.objects.select_related("category").all()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={"request": request})
        return success_response(data=serializer.data, message="Book retrieved successfully")

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial, context={"request": request})
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(data=serializer.data, message="Book updated successfully")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return success_response(data=None, message="Book deleted successfully")


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_book_order_status(request, pk):
    """
    Check if the authenticated user has ordered a specific book.
    GET /api/books/<id>/check-order/
    """
    try:
        book = Book.objects.get(pk=pk, status=Book.Status.PUBLISHED)
    except Book.DoesNotExist:
        return error_response(error="Book not found", status_code=404)
    
    # Check if user has ordered this book
    has_ordered = Order.objects.filter(
        user=request.user,
        books=book,
        status__in=[Order.Status.PAID, Order.Status.PENDING_VERIFICATION]
    ).exists()
    
    return success_response(
        data={"has_ordered": has_ordered},
        message="Order status retrieved successfully"
    )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_book(request, pk):
    """
    Download a book file. User must have a paid order containing this book.
    GET /api/books/<id>/download/
    """
    try:
        book = Book.objects.get(pk=pk)
    except Book.DoesNotExist:
        return error_response(error="Book not found", status_code=404)
    
    # Check if user has a paid order containing this book
    has_paid_order = Order.objects.filter(
        user=request.user,
        books=book,
        status=Order.Status.PAID
    ).exists()
    
    if not has_paid_order:
        return error_response(
            error="You must have a paid order to download this book. Please wait for admin confirmation.",
            status_code=403
        )
    
    # Check if book has an ebook file
    if not book.ebook_file:
        return error_response(error="Book file not available", status_code=404)
    
    try:
        file = book.ebook_file.open('rb')
        response = FileResponse(file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{book.title}.pdf"'
        return response
    except Exception as e:
        return error_response(error=f"Error serving file: {str(e)}", status_code=500)


class ReviewListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/books/<book_id>/reviews/  -> list reviews for a book
    POST /api/books/<book_id>/reviews/  -> create a review (authenticated)
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = ReviewSerializer
    
    def get_queryset(self):
        book_id = self.kwargs.get('book_id')
        return Review.objects.filter(book_id=book_id, is_approved=True).select_related('user')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(data=serializer.data, message="Reviews retrieved successfully")
    
    def create(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return error_response(error="Authentication required", status_code=401)
        
        book_id = self.kwargs.get('book_id')
        try:
            book = Book.objects.get(id=book_id, status=Book.Status.PUBLISHED)
        except Book.DoesNotExist:
            return error_response(error="Book not found", status_code=404)
        
        # Check if user has ordered this book
        has_ordered = Order.objects.filter(
            user=request.user,
            books=book,
            status__in=[Order.Status.PAID, Order.Status.PENDING_VERIFICATION]
        ).exists()
        
        if not has_ordered:
            return error_response(
                error="You can only review books that you have ordered. Please purchase this book first.",
                status_code=403
            )
        
        # Check if user already reviewed this book
        existing_review = Review.objects.filter(book=book, user=request.user).first()
        if existing_review:
            # Update existing review
            serializer = self.get_serializer(existing_review, data=request.data, context={"request": request})
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return success_response(data=serializer.data, message="Review updated successfully")
        
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save(book=book, user=request.user)
        return created_response(data=serializer.data, message="Review created successfully")


class RecentReviewListView(generics.ListAPIView):
    """
    GET /api/reviews/recent/  -> list latest approved reviews (top 5)

    Used on the public home page testimonials section.
    """

    permission_classes = (permissions.AllowAny,)
    serializer_class = ReviewSerializer

    def get_queryset(self):
        return (
            Review.objects.filter(is_approved=True)
            .select_related("user", "book")
            .order_by("-created_at")[:5]
        )

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(data=serializer.data, message="Recent reviews retrieved successfully")


class TestimonialListView(generics.ListAPIView):
    """
    GET /api/testimonials/  -> list approved testimonials
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = TestimonialSerializer
    queryset = Testimonial.objects.filter(is_approved=True).select_related('user')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(data=serializer.data, message="Testimonials retrieved successfully")


class TestimonialCreateView(generics.CreateAPIView):
    """
    POST /api/testimonials/  -> create a testimonial
    """
    permission_classes = (permissions.AllowAny,)
    serializer_class = TestimonialSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        if request.user.is_authenticated:
            serializer.save(user=request.user)
        else:
            serializer.save()
        return created_response(data=serializer.data, message="Testimonial submitted successfully. It will be reviewed before publishing.")


class ReviewStatsAdminView(APIView):
    """
    GET /api/books/admin/reviews/stats/  -> aggregate review statistics for admin dashboard

    Returns:
        {
          "total_reviews": int,
          "approved_reviews": int,
          "pending_reviews": int,
          "average_rating": float,
          "latest_reviews": [ ... up to 10 latest reviews ... ]
        }
    """

    permission_classes = (IsAdminUserRole,)

    def get(self, request, *args, **kwargs):
        total_reviews = Review.objects.count()
        approved_reviews = Review.objects.filter(status=Review.Status.APPROVED).count()
        pending_reviews = Review.objects.filter(status=Review.Status.PENDING).count()

        avg = (
            Review.objects.filter(is_approved=True).aggregate(avg_rating=Avg("rating"))[
                "avg_rating"
            ]
            or 0
        )

        latest_qs = (
            Review.objects.select_related("book", "user")
            .order_by("-created_at")[:10]
        )
        latest_reviews = AdminReviewSerializer(
            latest_qs, many=True, context={"request": request}
        ).data

        data = {
            "total_reviews": total_reviews,
            "approved_reviews": approved_reviews,
            "pending_reviews": pending_reviews,
            "average_rating": float(round(avg, 2)) if avg is not None else 0.0,
            "latest_reviews": latest_reviews,
        }

        return success_response(data=data, message="Review stats retrieved successfully")


class ReviewAdminListView(generics.ListAPIView):
    """
    GET /api/books/admin/reviews/  -> list reviews for admin with filters & ordering
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = AdminReviewSerializer

    def get_queryset(self):
        qs = Review.objects.select_related("book", "user").all()

        status_param = self.request.query_params.get("status")
        if status_param:
            if status_param.upper() in Review.Status.values:
                qs = qs.filter(status=status_param.upper())

        rating = self.request.query_params.get("rating")
        if rating and str(rating).isdigit():
            qs = qs.filter(rating=int(rating))

        ordering = self.request.query_params.get("ordering", "-created_at")
        allowed_orderings = [
            "id",
            "-id",
            "created_at",
            "-created_at",
            "rating",
            "-rating",
            "status",
            "-status",
        ]
        if ordering in allowed_orderings:
            qs = qs.order_by(ordering)
        else:
            qs = qs.order_by("-created_at")

        return qs

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={"request": request})
            paginated = self.get_paginated_response(serializer.data)
            return success_response(
                data={
                    "count": paginated.data["count"],
                    "next": paginated.data["next"],
                    "previous": paginated.data["previous"],
                    "results": paginated.data["results"],
                },
                message="Reviews retrieved successfully",
            )

        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(
            data={
                "count": queryset.count(),
                "next": None,
                "previous": None,
                "results": serializer.data,
            },
            message="Reviews retrieved successfully",
        )


class ReviewAdminDetailView(generics.RetrieveUpdateAPIView):
    """
    Admin retrieve/update a single review.

    PATCH /api/books/admin/reviews/<id>/  with {"status": "..."} to approve/reject.
    """

    permission_classes = (IsAdminUserRole,)
    serializer_class = AdminReviewSerializer
    queryset = Review.objects.select_related("book", "user").all()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={"request": request})
        return success_response(data=serializer.data, message="Review retrieved successfully")

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial, context={"request": request})
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(data=serializer.data, message="Review updated successfully")
