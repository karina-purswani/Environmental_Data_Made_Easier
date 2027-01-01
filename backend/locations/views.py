from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Location
from .serializers import LocationSerializer


class LocationPagination(PageNumberPagination):
    page_size = 20


class LocationListView(APIView):
    """Read-only list endpoint returning active saved locations."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        queryset = Location.objects.filter(is_active=True).order_by('display_name', 'id')
        paginator = LocationPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = LocationSerializer(page, many=True)

        return Response(
            {
                'status': 'ok',
                'count': paginator.page.paginator.count,
                'next': paginator.get_next_link(),
                'previous': paginator.get_previous_link(),
                'results': serializer.data,
            },
            status=status.HTTP_200_OK,
        )
