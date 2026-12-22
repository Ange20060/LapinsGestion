from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from .services import get_dashboard_overview
from .serializers import DashboardOverviewSerializer


class DashboardOverviewView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        data = get_dashboard_overview()

        serializer = DashboardOverviewSerializer(data)

        return Response(serializer.data)
