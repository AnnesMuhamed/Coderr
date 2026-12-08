from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsBusinessUserOrReadOnly(BasePermission):
    """Allows everyone to read, only business users to create offers."""

    def has_permission(self, request, view):
        """Checks if the user may use this view."""
        if request.method in SAFE_METHODS:
            return True
        is_logged_in = request.user.is_authenticated
        return is_logged_in and request.user.profile.type == 'business'


class IsOfferOwnerOrReadOnly(BasePermission):
    """Allows everyone to read an offer, only its creator to change it."""

    def has_object_permission(self, request, view, obj):
        """Checks if the user may read or change this offer."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
