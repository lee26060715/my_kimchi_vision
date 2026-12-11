from rest_framework import serializers
from django.conf import settings
from django.urls import reverse
from .models import Device, AIModel
from .model_utils import validate_ai_model

from .models import (
    InspectionJob,
    InferenceEvent,
    DetectionResult,
)


class DetectionResultSerializer(serializers.ModelSerializer):

    class_name = serializers.CharField(
        source="defect_class.class_name",
        read_only=True,
    )

    bbox = serializers.SerializerMethodField()

    def get_bbox(self, obj):
        return [obj.x1, obj.y1, obj.x2, obj.y2]

    class Meta:
        model = DetectionResult
        fields = (
            "class_name",
            "confidence",
            "bbox",
        )


class InferenceEventSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="event_id",
        read_only=True,
    )

    detections = DetectionResultSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = InferenceEvent
        fields = (
            "id",
            "decision",
            "inference_ms",
            "detections",
        )


class InspectionJobSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(
        source="job_id",
        read_only=True,
    )

    image_path = serializers.SerializerMethodField()

    result = InferenceEventSerializer(
        read_only=True,
        allow_null=True,
    )

    def get_image_path(self, obj):
        return reverse(
            "inspection-image",
            kwargs={"pk": obj.job_id},
        )

    class Meta:
        model = InspectionJob
        fields = (
            "id",
            "device_id",
            "model_id",
            "image_path",
            "created_at",
            "status",
            "error_message",
            "result",
        )

class InspectionCreateSerializer(serializers.Serializer):
    device_id = serializers.PrimaryKeyRelatedField(
        queryset=Device.objects.all(),
        source="device"
    )

    model_id = serializers.PrimaryKeyRelatedField(
        queryset=AIModel.objects.all(),
        source="model"
    )

    sample_key = serializers.ChoiceField(
        choices=["sample01"]
    )

    def validate_sample_key(self, value):
        image_path = settings.BASE_DIR / "samples" / f"{value}.jpg"

        if not image_path.is_file():
            raise serializers.ValidationError(
                "샘플 이미지가 존재하지 않습니다."
            )

        return value
    
    def validate_model_id(self, value):
        try:
            validate_ai_model(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))

        return value

class DeviceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(
        source="device_id", read_only=True
    )
    name = serializers.CharField(
        source="device_name", read_only=True
    )

    class Meta:
        model = Device
        fields = ("id", "name")


class AIModelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(
        source="model_id", read_only=True
    )
    name = serializers.CharField(
        source="model_name", read_only=True
    )

    is_operational = serializers.SerializerMethodField()

    def get_is_operational(self, obj):
        return obj.model_key == settings.AI_MODEL_KEY

    class Meta:
        model = AIModel
        fields = (
            "id",
            "name",
            "model_key",
            "is_operational",
        )

class StatisticsQuerySerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    def validate(self, attrs):
        if attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError(
                "시작 날짜는 종료 날짜보다 늦을 수 없습니다."
            )

        return attrs