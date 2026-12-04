from rest_framework import serializers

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
        # 인증된 이미지 제공 기능 구현 전까지 null 반환
        return None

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