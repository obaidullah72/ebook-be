from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from utils.responses import (
    success_response,
    created_response,
    error_response,
    validation_error_response,
)

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    CustomTokenObtainPairSerializer,
)


User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    POST /api/users/register/
    """

    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            response_data = UserSerializer(user, context={'request': request}).data
            return created_response(
                data=response_data, message="User registered successfully"
            )
        return validation_error_response(
            errors=serializer.errors, message="Registration failed"
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    POST /api/users/login/
    """

    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            # Extract error message from serializer validation error
            error_msg = "Invalid credentials"
            if hasattr(e, "detail"):
                if isinstance(e.detail, dict):
                    # If it's a dict, get the first value or use the dict itself
                    if "non_field_errors" in e.detail:
                        error_msg = e.detail["non_field_errors"][0] if isinstance(e.detail["non_field_errors"], list) else e.detail["non_field_errors"]
                    else:
                        error_msg = list(e.detail.values())[0][0] if e.detail else error_msg
                elif isinstance(e.detail, list):
                    error_msg = e.detail[0] if e.detail else error_msg
                else:
                    error_msg = str(e.detail)
            return error_response(
                error=error_msg,
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        return success_response(
            data=serializer.validated_data,
            message="Login successful",
            status_code=status.HTTP_200_OK,
        )


class CustomTokenRefreshView(TokenRefreshView):
    """
    POST /api/users/refresh/
    """

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            error_msg = "Invalid refresh token"
            if hasattr(e, "detail"):
                if isinstance(e.detail, dict):
                    error_msg = e.detail
                elif isinstance(e.detail, list):
                    error_msg = e.detail[0] if e.detail else error_msg
                else:
                    error_msg = str(e.detail)
            return error_response(
                error=error_msg,
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        return success_response(
            data=serializer.validated_data,
            message="Token refreshed successfully",
            status_code=status.HTTP_200_OK,
        )


class MeView(APIView):
    """
    GET /api/users/profile/
    """

    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        serializer = UserSerializer(request.user, context={'request': request})
        return success_response(
            data=serializer.data, message="User profile retrieved successfully"
        )


class UserListView(generics.ListAPIView):
    """
    GET /api/users/
    List all users (Admin only)
    Supports ordering via ?ordering=field_name or ?ordering=-field_name
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()
        # Only allow admins to see all users
        if self.request.user.role != 'ADMIN':
            # Non-admins can only see themselves
            queryset = queryset.filter(id=self.request.user.id)
        
        # Get ordering parameter from query string
        ordering = self.request.query_params.get("ordering", "-created_at")
        # Validate ordering field to prevent SQL injection
        allowed_orderings = [
            "id", "-id",
            "created_at", "-created_at",
            "username", "-username",
            "email", "-email",
            "first_name", "-first_name",
            "last_name", "-last_name",
            "role", "-role",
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
            serializer = self.get_serializer(page, many=True, context={'request': request})
            paginated_response = self.get_paginated_response(serializer.data)
            # Wrap paginated response in our standard format
            return success_response(
                data={
                    'count': paginated_response.data['count'],
                    'next': paginated_response.data['next'],
                    'previous': paginated_response.data['previous'],
                    'results': paginated_response.data['results'],
                },
                message="Users retrieved successfully"
            )
        # If pagination is not enabled, return all results
        serializer = self.get_serializer(queryset, many=True, context={'request': request})
        return success_response(
            data={
                'count': queryset.count(),
                'next': None,
                'previous': None,
                'results': serializer.data
            },
            message="Users retrieved successfully"
        )


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/users/<id>/   -> retrieve user
    PUT    /api/users/<id>/   -> update user (full)
    PATCH  /api/users/<id>/   -> update user (partial)
    DELETE /api/users/<id>/   -> delete user
    Admin only for all operations except users viewing themselves
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()
        # Only allow admins to access all users
        if self.request.user.role != 'ADMIN':
            # Non-admins can only access themselves
            queryset = queryset.filter(id=self.request.user.id)
        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, context={'request': request})
        return success_response(
            data=serializer.data, message="User retrieved successfully"
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        # Check if user is admin or updating themselves
        if request.user.role != 'ADMIN' and instance.id != request.user.id:
            return error_response(
                error="You do not have permission to update this user.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        
        serializer = self.get_serializer(instance, data=request.data, partial=partial, context={'request': request})
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return success_response(
            data=serializer.data, message="User updated successfully"
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Only admins can delete users, and they cannot delete themselves
        if request.user.role != 'ADMIN':
            return error_response(
                error="You do not have permission to delete users.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        
        if instance.id == request.user.id:
            return error_response(
                error="You cannot delete your own account.",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        
        self.perform_destroy(instance)
        return success_response(
            data=None, message="User deleted successfully"
        )

