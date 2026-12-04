from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from .models import InspectionJob
from .serializers import InspectionJobSerializer


class InspectionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):

    serializer_class = InspectionJobSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):

        queryset = InspectionJob.objects.all()

        if not self.request.user.is_staff:
            queryset = queryset.filter(
                user=self.request.user
            )

        return queryset.order_by("-job_id")