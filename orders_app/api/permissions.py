from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerUserOrReadOnly(BasePermission):
    """Allows only customer users to create orders."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        is_logged_in = request.user.is_authenticated
        return is_logged_in and request.user.profile.type == 'customer'
