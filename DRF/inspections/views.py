import pandas as pd

from django.conf import settings
from django.http import FileResponse
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser

from .serializers import StatisticsQuerySerializer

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

from django.db import transaction

from .services import create_inspection_job
from .model_utils import MOCK_MODEL_KEY, validate_ai_model
from .tasks import run_inspection_task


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

        job = None

        try:
            with transaction.atomic():
                job = create_inspection_job(
                    user=request.user,
                    **serializer.validated_data,
                )

                transaction.on_commit(
                    lambda: run_inspection_task.delay(
                        job.job_id
                    )
                )

        except Exception:
            logger.exception("검사 업무 등록 또는 전달 실패")

            if job is not None:
                InspectionJob.objects.filter(
                    job_id=job.job_id,
                    status=InspectionJob.Status.PENDING,
                ).update(
                    status=InspectionJob.Status.FAILED,
                    error_message="검사 업무 전달에 실패했습니다.",
                )

            return Response(
                {
                    "detail": "검사 요청 처리 중 오류가 발생했습니다."
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        output_serializer = InspectionJobSerializer(job)

        return Response(
            output_serializer.data,
            status=status.HTTP_202_ACCEPTED,
        )

    @action(detail=True, methods=["get"])
    def image(self, request, pk=None):

        job = self.get_object()

        samples_dir = (
            settings.BASE_DIR / "samples"
        ).resolve()

        image_path = (
            settings.BASE_DIR / job.input_ref
        ).resolve()

        if (
            not image_path.is_relative_to(samples_dir)
            or image_path.suffix.lower() != ".jpg"
            or not image_path.is_file()
        ):
            raise NotFound("검사 이미지가 존재하지 않습니다.")

        response = FileResponse(
            image_path.open("rb"),
            content_type="image/jpeg",
        )

        response["Cache-Control"] = "private, no-store"

        return response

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
    serializer_class = AIModelSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        models = AIModel.objects.filter(
            model_key__in=[
                MOCK_MODEL_KEY,
                settings.AI_MODEL_KEY,
            ]
        ).order_by("model_id")

        valid_ids = []

        for model in models:
            try:
                validate_ai_model(model)
            except ValueError:
                continue

            valid_ids.append(model.model_id)

        return models.filter(model_id__in=valid_ids)

class DailyStatisticsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        # 1. 요청 날짜 검증
        serializer = StatisticsQuerySerializer(
            data=request.query_params
        )
        serializer.is_valid(raise_exception=True)

        start_date = serializer.validated_data[
            "start_date"
        ].isoformat()

        end_date = serializer.validated_data[
            "end_date"
        ].isoformat()

        # 2. Data Mart 경로 설정
        file_path = (
            settings.BASE_DIR
            / "lakehouse"
            / "gold"
            / "mart_daily.parquet"
        )

        # 3. 파일 존재 여부 확인
        if not file_path.is_file():
            return Response(
                {"detail": "통계 데이터가 아직 생성되지 않았습니다."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # 4. Parquet 데이터 읽기
        df = pd.read_parquet(file_path)

        # 5. 날짜 범위 필터링
        df = df.loc[
            (df["date"] >= start_date)
            & (df["date"] <= end_date)
        ].sort_values("date")

        # 6. 응답 데이터 생성
        results = []

        for row in df.itertuples(index=False):
            ok = int(row.ok_count)
            ng = int(row.ng_count)

            denominator = ok + ng

            ng_rate = (
                round(ng / denominator * 100, 2)
                if denominator > 0
                else None
            )

            results.append({
                "date": row.date,
                "total": int(row.total_count),
                "ok": ok,
                "ng": ng,
                "unknown": int(row.unknown_count),
                "ng_rate": ng_rate,
                "detection_count": int(row.detection_count),
            })

        return Response(
            results,
            status=status.HTTP_200_OK,
        )

class DefectStatisticsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        # 1. 요청 날짜 검증
        serializer = StatisticsQuerySerializer(
            data=request.query_params
        )
        serializer.is_valid(raise_exception=True)

        start_date = serializer.validated_data[
            "start_date"
        ].isoformat()

        end_date = serializer.validated_data[
            "end_date"
        ].isoformat()

        # 2. Data Mart 경로 설정
        file_path = (
            settings.BASE_DIR
            / "lakehouse"
            / "gold"
            / "mart_defect.parquet"
        )

        # 3. 파일 존재 여부 확인
        if not file_path.is_file():
            return Response(
                {"detail": "통계 데이터가 아직 생성되지 않았습니다."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        # 4. Parquet 데이터 읽기
        df = pd.read_parquet(file_path)

        # 5. 날짜 범위 필터링
        df = df.loc[
            (df["date"] >= start_date)
            & (df["date"] <= end_date)
        ]

        # 6. 결함 유형별 검출 건수 합산
        grouped = df.groupby(
            ["class_id", "class_name"],
            as_index=False,
        ).agg(
            detection_count=("detection_count", "sum")
        )

        grouped = grouped.sort_values("class_id")

        # 7. 응답 데이터 생성
        results = []

        for row in grouped.itertuples(index=False):
            results.append({
                "class_id": int(row.class_id),
                "class_name": row.class_name,
                "detection_count": int(row.detection_count),
            })

        return Response(
            results,
            status=status.HTTP_200_OK,
        )