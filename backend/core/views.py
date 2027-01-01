from datetime import datetime, timezone

from django.db import DatabaseError, connection
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        timestamp = datetime.now(timezone.utc).isoformat()
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
                cursor.fetchone()
        except DatabaseError:
            return Response(
                {
                    'status': 'unhealthy',
                    'database': 'disconnected',
                    'timestamp': timestamp,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                'status': 'healthy',
                'database': 'connected',
                'timestamp': timestamp,
            },
            status=status.HTTP_200_OK,
        )
