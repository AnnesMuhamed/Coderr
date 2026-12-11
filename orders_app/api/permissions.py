from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerUserOrReadOnly(BasePermission):
    """Allows only customer users to create orders."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        is_logged_in = request.user.is_authenticated
        return is_logged_in and request.user.profile.type == 'customer'


class IsOrderBusinessUserOrAdmin(BasePermission):
    """Allows the business user to update and only admins to delete."""

    def has_object_permission(self, request, view, obj):
        if request.method == 'DELETE':
            return request.user.is_staff
        return obj.business_user == request.user
