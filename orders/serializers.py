from rest_framework import serializers
from django.contrib.auth import get_user_model
from book.models import Book
from .models import Order

User = get_user_model()


class BookOrderSerializer(serializers.ModelSerializer):
    """Simplified book serializer for order display"""
    class Meta:
        model = Book
        fields = ["id", "title", "author", "price", "cover_image"]


class OrderSerializer(serializers.ModelSerializer):
    books = BookOrderSerializer(many=True, read_only=True)
    book_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=True
    )
    user = serializers.StringRelatedField(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="user",
        write_only=True,
        required=False
    )
    receipt_url = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "user_id",
            "books",
            "book_ids",
            "total_amount",
            "payment_method",
            "status",
            "transaction_id",
            "receipt",
            "receipt_url",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user", "books", "total_amount", "created_at", "updated_at"]

    def get_receipt_url(self, obj):
        """Return absolute URL for receipt"""
        if obj.receipt:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.receipt.url)
        return None

    def create(self, validated_data):
        book_ids = validated_data.pop("book_ids", [])
        user = validated_data.pop("user", None)
        
        # Get user from request if not provided
        if not user:
            request = self.context.get("request")
            if request and request.user:
                user = request.user
            else:
                raise serializers.ValidationError("User is required")

        if not book_ids or len(book_ids) == 0:
            raise serializers.ValidationError("At least one book is required")

        # Calculate total amount
        books = Book.objects.filter(id__in=book_ids)
        if books.count() != len(book_ids):
            raise serializers.ValidationError("Some books not found")
        
        total_amount = sum(float(book.price) for book in books)
        
        # Create order
        order = Order.objects.create(user=user, total_amount=total_amount, **validated_data)
        order.books.set(books)
        
        return order
