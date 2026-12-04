import logging

from rest_framework import mixins, viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Device, AIModel
from .serializers import DeviceSerializer, AIModelSerializer

from .models import InspectionJob
from .serializers import (
    InspectionJobSerializer,
    InspectionCreateSerializer,
)
from .services import run_inspection


logger = logging.getLogger(__name__)


class InspectionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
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

    def get_serializer_class(self):
        if self.action == "create":
            return InspectionCreateSerializer

        return InspectionJobSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:
            job = run_inspection(
                user=request.user,
                **serializer.validated_data,
            )

        except Exception:
            logger.exception("검사 처리 실패")

            return Response(
                {
                    "detail": "검사 처리 중 오류가 발생했습니다."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        output_serializer = InspectionJobSerializer(job)

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED,
        )

class DeviceViewSet(
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Device.objects.all().order_by("device_id")
    serializer_class = DeviceSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None


class AIModelViewSet(
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    queryset = AIModel.objects.all().order_by("model_id")
    serializer_class = AIModelSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None