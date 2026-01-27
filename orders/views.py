from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from django.contrib.auth import get_user_model

from utils.responses import success_response, created_response, error_response
from .models import Order
from .serializers import OrderSerializer
from book.permissions import IsAdminUserRole

User = get_user_model()


class OrderListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/orders/     -> list user's orders (or all orders if admin)
    POST /api/orders/     -> create new order
    """
    serializer_class = OrderSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        queryset = Order.objects.select_related("user").prefetch_related("books").all()
        
        # Non-admins can only see their own orders
        if self.request.user.role != "ADMIN":
            queryset = queryset.filter(user=self.request.user)
        
        # Admin can filter by user
        user_id = self.request.query_params.get("user_id")
        if user_id and self.request.user.role == "ADMIN":
            queryset = queryset.filter(user_id=user_id)
        
        # Filter by status
        status_filter = self.request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Get ordering parameter from query string
        ordering = self.request.query_params.get("ordering", "-created_at")
        # Validate ordering field to prevent SQL injection
        allowed_orderings = [
            "id", "-id",
            "created_at", "-created_at",
            "total_amount", "-total_amount",
            "status", "-status",
        ]
        if ordering in allowed_orderings:
            queryset = queryset.order_by(ordering)
        else:
            queryset = queryset.order_by("-created_at")  # Default: newest first
        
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
                message="Orders retrieved successfully"
            )
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(
            data={
                "count": queryset.count(),
                "next": None,
                "previous": None,
                "results": serializer.data
            },
            message="Orders retrieved successfully"
        )

    def create(self, request, *args, **kwargs):
        # Handle FormData for receipt upload
        data = request.data.copy()
        if 'book_ids' in data and isinstance(data['book_ids'], str):
            try:
                import json
                data['book_ids'] = json.loads(data['book_ids'])
            except:
                pass
        
        serializer = self.get_serializer(data=data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        response_data = OrderSerializer(order, context={"request": request}).data
        return created_response(
            data=response_data,
            message="Order created successfully"
        )


class OrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/orders/<id>/   -> retrieve order
    PATCH  /api/orders/<id>/   -> update order (admin only for status)
    DELETE /api/orders/<id>/   -> delete order
    """
    serializer_class = OrderSerializer
    permission_classes = (permissions.IsAuthenticated,)
    queryset = Order.objects.select_related("user").prefetch_related("books").all()

    def get_queryset(self):
        queryset = super().get_queryset()
        # Non-admins can only access their own orders
        if self.request.user.role != "ADMIN":
            queryset = queryset.filter(user=self.request.user)
        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={"request": request})
        return success_response(
            data=serializer.data,
            message="Order retrieved successfully"
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        
        # Non-admins can only update their own orders and only certain fields
        if request.user.role != "ADMIN" and instance.user != request.user:
            return error_response(
                error="You do not have permission to update this order.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        
        # Non-admins can only update transaction_id and receipt
        if request.user.role != "ADMIN":
            allowed_fields = {"transaction_id", "receipt"}
            data = {k: v for k, v in request.data.items() if k in allowed_fields}
        else:
            data = request.data
        
        serializer = self.get_serializer(instance, data=data, partial=partial, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return success_response(
            data=serializer.data,
            message="Order updated successfully"
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Only admins can delete orders
        if request.user.role != "ADMIN":
            return error_response(
                error="You do not have permission to delete orders.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        
        self.perform_destroy(instance)
        return success_response(
            data=None,
            message="Order deleted successfully"
        )


class MyOrdersView(generics.ListAPIView):
    """
    GET /api/orders/my/   -> get current user's orders
    """
    serializer_class = OrderSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).select_related("user").prefetch_related("books").order_by("-created_at")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True, context={"request": request})
        return success_response(
            data=serializer.data,
            message="Orders retrieved successfully"
        )


class MyDownloadsView(APIView):
    """
    GET /api/orders/downloads/my/   -> get books from paid orders (downloadable books)
    """
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        # Get all paid orders for the user
        paid_orders = Order.objects.filter(
            user=request.user,
            status=Order.Status.PAID
        ).prefetch_related('books')
        
        # Collect unique books from all paid orders
        books_dict = {}
        for order in paid_orders:
            for book in order.books.all():
                if book.id not in books_dict:
                    # Get cover image URL
                    cover_image_url = None
                    if book.cover_image:
                        request_obj = request
                        cover_image_url = request_obj.build_absolute_uri(book.cover_image.url)
                    
                    books_dict[book.id] = {
                        'id': book.id,
                        'title': book.title,
                        'author': book.author,
                        'cover_image_url': cover_image_url,
                        'price': str(book.price),
                        'description': book.description,
                        'order_date': order.created_at.isoformat(),
                        'order_id': order.id
                    }
        
        downloads = list(books_dict.values())
        return success_response(
            data=downloads,
            message="Downloads retrieved successfully"
        )
