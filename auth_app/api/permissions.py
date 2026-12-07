from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsProfileOwnerOrReadOnly(BasePermission):
    """Allows everyone to read a profile, only its owner to change it."""

    def has_object_permission(self, request, view, obj):
        """Checks if the user may read or change this profile."""
        if request.method in SAFE_METHODS:
            return True
        return obj.user == request.user
