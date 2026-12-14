from rest_framework.pagination import PageNumberPagination


class OfferPagination(PageNumberPagination):
    """Splits the offer list into pages of six offers."""
    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 100
