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
    """

    queryset = User.objects.all().order_by('-created_at')
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()
        # Only allow admins to see all users
        if self.request.user.role != 'ADMIN':
            # Non-admins can only see themselves
            queryset = queryset.filter(id=self.request.user.id)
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

