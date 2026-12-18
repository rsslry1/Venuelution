from django.core.paginator import Paginator


PAGE_SIZE_OPTIONS = (5, 10, 20, 50, 100)


def paginate(request, items, page_parameter="page"):
    """Paginate a queryset with a safe, shared page-size setting."""
    try:
        page_size = int(request.GET.get("page_size", 5))
    except (TypeError, ValueError):
        page_size = 5
    if page_size not in PAGE_SIZE_OPTIONS:
        page_size = 5
    page_obj = Paginator(items, page_size).get_page(request.GET.get(page_parameter))
    return page_obj, page_size
