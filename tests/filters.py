"""RequestFilter subclasses registered in FILTER_MERGER_CLASSES by the tests."""

from django_filtersmerger import RequestFilter


class ColorFilter(RequestFilter):
    """Keeps the items of the color in COLOR."""

    PARAM = "COLOR"

    def filter_queryset(self, queryset, **kwargs):
        color = self.get_param(self.PARAM)
        if color in [None, ""]:
            return queryset
        return queryset.filter(color=color)


class SizeFilter(RequestFilter):
    """Keeps the items at least as big as SIZE."""

    PARAM = "SIZE"

    def filter_queryset(self, queryset, **kwargs):
        size = self.get_param(self.PARAM)
        if size in [None, ""]:
            return queryset
        return queryset.filter(size__gte=int(size))


class CloneFilter(RequestFilter):
    """Returns a copy of the queryset without filtering anything, and has no PARAM."""

    def filter_queryset(self, queryset, **kwargs):
        return queryset.all()


class KwargsFilter(RequestFilter):
    """Keeps the items of the color passed as keyword argument, ignoring the params."""

    PARAM = "KWARGS"

    def filter_queryset(self, queryset, **kwargs):
        if "color" not in kwargs:
            return queryset
        return queryset.filter(color=kwargs["color"])


# the names below are the ones the template tags sort into the extra and spatial groups


class DjangoBaseWebixFilter(RequestFilter):
    """Same name as the django-webix column filter, left out of the extra filters."""

    PARAM = "filters"


class SpatialFilter(RequestFilter):
    """The only filter grouped as spatial."""

    PARAM = "GEOFILTER"
