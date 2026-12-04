from django.contrib import admin

from .models import (
    Device,
    AIModel,
    InspectionJob,
    InferenceEvent,
    DefectClass,
    DetectionResult,
    LakehouseRaw,
)


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = (
        "device_id",
        "device_code",
        "device_name",
        "device_type",
    )


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = (
        "model_id",
        "model_key",
        "model_name",
        "version",
        "imgsz",
        "conf",
    )


@admin.register(InspectionJob)
class InspectionJobAdmin(admin.ModelAdmin):
    list_display = (
        "job_id",
        "user",
        "device",
        "model",
        "status",
        "created_at",
    )
    list_filter = ("status", "created_at")


@admin.register(InferenceEvent)
class InferenceEventAdmin(admin.ModelAdmin):
    list_display = (
        "event_id",
        "job",
        "decision",
        "inference_ms",
        "recorded_at",
    )
    list_filter = ("decision",)


@admin.register(DefectClass)
class DefectClassAdmin(admin.ModelAdmin):
    list_display = (
        "class_id",
        "class_name",
    )


@admin.register(DetectionResult)
class DetectionResultAdmin(admin.ModelAdmin):
    list_display = (
        "detection_id",
        "event",
        "defect_class",
        "confidence",
    )
    list_filter = ("defect_class",)


@admin.register(LakehouseRaw)
class LakehouseRawAdmin(admin.ModelAdmin):
    list_display = (
        "raw_id",
        "job",
        "object_uri",
    )