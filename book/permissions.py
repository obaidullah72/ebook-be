from rest_framework.permissions import BasePermission


class IsAdminUserRole(BasePermission):
    """
    Allows access only to admin users.

    A user is considered admin if:
      - authenticated AND
      - (user.role == 'ADMIN' OR user.is_staff is True)
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        role = getattr(user, "role", None)
        return bool(role == "ADMIN" or getattr(user, "is_staff", False))

