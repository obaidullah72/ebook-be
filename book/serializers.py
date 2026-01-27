from rest_framework import serializers

from .models import Category, Book


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "is_active", "created_at", "updated_at"]


class BookListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()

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
            "created_at",
        ]

    def get_cover_image_url(self, obj):
        request = self.context.get("request")
        if not obj.cover_image:
            return None
        url = obj.cover_image.url
        return request.build_absolute_uri(url) if request else url


class BookDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    cover_image_url = serializers.SerializerMethodField()
    ebook_file_url = serializers.SerializerMethodField()
    preview_file_url = serializers.SerializerMethodField()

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
            "created_at",
            "updated_at",
        ]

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

