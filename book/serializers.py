from rest_framework import serializers

from .models import Category, Book, Review, Testimonial


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "is_active", "created_at", "updated_at"]


class BookListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()
    average_rating = serializers.ReadOnlyField()
    total_reviews = serializers.ReadOnlyField()

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "slug",
            "author",
            "price",
            "status",
            "category",
            "cover_image_url",
            "average_rating",
            "total_reviews",
            "created_at",
        ]

    def get_cover_image_url(self, obj):
        request = self.context.get("request")
        if not obj.cover_image:
            return None
        url = obj.cover_image.url
        return request.build_absolute_uri(url) if request else url


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    
    class Meta:
        model = Review
        fields = [
            'id',
            'user',
            'user_name',
            'user_email',
            'book_title',
            'rating',
            'comment',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['user', 'created_at', 'updated_at']


class AdminReviewSerializer(serializers.ModelSerializer):
    """Serializer for admin-facing review listing with book and user details."""

    user_name = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_id = serializers.IntegerField(source='book.id', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id',
            'book_id',
            'book_title',
            'user_name',
            'user_email',
            'rating',
            'comment',
            'status',
            'is_approved',
            'created_at',
        ]
        read_only_fields = ['created_at']


class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()
    ebook_file_url = serializers.SerializerMethodField()
    preview_file_url = serializers.SerializerMethodField()
    average_rating = serializers.ReadOnlyField()
    total_reviews = serializers.ReadOnlyField()
    reviews = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "slug",
            "author",
            "description",
            "price",
            "status",
            "category",
            "cover_image_url",
            "ebook_file_url",
            "preview_file_url",
            "average_rating",
            "total_reviews",
            "reviews",
            "created_at",
            "updated_at",
        ]
    
    def get_reviews(self, obj):
        """Get approved reviews for the book"""
        approved_reviews = obj.reviews.filter(is_approved=True).select_related('user')[:10]
        return ReviewSerializer(approved_reviews, many=True, context=self.context).data

    def _abs(self, request, url):
        return request.build_absolute_uri(url) if request else url

    def get_cover_image_url(self, obj):
        request = self.context.get("request")
        if not obj.cover_image:
            return None
        return self._abs(request, obj.cover_image.url)

    def get_ebook_file_url(self, obj):
        # For customers: we generally should NOT expose the full file URL publicly.
        # We'll keep it present for now (admin/testing), and later we'll replace
        # with a secure download endpoint.
        request = self.context.get("request")
        if not obj.ebook_file:
            return None
        return self._abs(request, obj.ebook_file.url)

    def get_preview_file_url(self, obj):
        request = self.context.get("request")
        if not obj.preview_file:
            return None
        return self._abs(request, obj.preview_file.url)


class BookAdminSerializer(serializers.ModelSerializer):
    """
    Serializer used for admin CRUD operations on books.

    This exposes all fields so admins can fully manage Book instances,
    while public APIs continue to use the more restricted list/detail serializers.
    """
    category_detail = CategorySerializer(source='category', read_only=True)

    class Meta:
        model = Book
        fields = "__all__"

    def to_representation(self, instance):
        """Override to include full category object in response"""
        representation = super().to_representation(instance)
        # Replace category ID with full category object
        if instance.category:
            representation['category'] = CategorySerializer(instance.category).data
        else:
            representation['category'] = None
        # Remove the category_detail field we added
        representation.pop('category_detail', None)
        return representation


class TestimonialSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    
    class Meta:
        model = Testimonial
        fields = ['id', 'user', 'user_name', 'name', 'email', 'content', 'rating', 'is_featured', 'created_at']
        read_only_fields = ['created_at']

