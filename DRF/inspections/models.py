from django.conf import settings
from django.db import models
from django.db.models import Q, F
from django.core.validators import RegexValidator


# 1. 검사 장치
class Device(models.Model):

    class DeviceType(models.TextChoices):
        SAMPLE = "sample", "Sample"
        CAMERA = "camera", "Camera"

    device_id = models.BigAutoField(primary_key=True)
    device_code = models.CharField(max_length=50, unique=True)
    device_name = models.CharField(max_length=100)
    device_type = models.CharField(
        max_length=20,
        choices=DeviceType.choices,
    )

    def __str__(self):
        return self.device_name


# 2. AI 모델
class AIModel(models.Model):

    model_id = models.BigAutoField(primary_key=True)
    model_key = models.CharField(max_length=100, unique=True)
    model_name = models.CharField(max_length=100)
    version = models.CharField(max_length=50)
    imgsz = models.PositiveIntegerField()
    conf = models.FloatField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(imgsz__gt=0),
                name="ai_model_imgsz_positive",
            ),
            models.CheckConstraint(
                condition=Q(conf__gte=0, conf__lte=1),
                name="ai_model_conf_range",
            ),
        ]

    def __str__(self):
        return self.model_key


# 3. 검사 요청
class InspectionJob(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        STARTED = "STARTED", "Started"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"

    job_id = models.BigAutoField(primary_key=True)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="inspection_jobs",
    )

    device = models.ForeignKey(
        Device,
        on_delete=models.PROTECT,
        related_name="inspection_jobs",
    )

    model = models.ForeignKey(
        AIModel,
        on_delete=models.PROTECT,
        related_name="inspection_jobs",
    )

    input_ref = models.CharField(max_length=500)

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    error_message = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        indexes = [
            models.Index(fields=["user", "created_at"]),
        ]

    def __str__(self):
        return f"Job {self.job_id} - {self.status}"


# 4. 검사 판정 결과
class InferenceEvent(models.Model):

    class Decision(models.TextChoices):
        OK = "OK", "OK"
        NG = "NG", "NG"
        UNKNOWN = "UNKNOWN", "Unknown"

    event_id = models.BigAutoField(primary_key=True)

    job = models.OneToOneField(
        InspectionJob,
        on_delete=models.PROTECT,
        related_name="result",
    )

    decision = models.CharField(
        max_length=7,
        choices=Decision.choices,
    )

    recorded_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    inference_ms = models.FloatField(
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(inference_ms__isnull=True)
                    | Q(inference_ms__gte=0)
                ),
                name="inference_ms_nonnegative",
            ),
        ]

    def __str__(self):
        return f"Event {self.event_id} - {self.decision}"


# 5. 이물 유형 사전
class DefectClass(models.Model):

    class_id = models.BigAutoField(primary_key=True)
    class_name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.class_name


# 6. 개별 검출 객체
class DetectionResult(models.Model):

    detection_id = models.BigAutoField(primary_key=True)

    event = models.ForeignKey(
        InferenceEvent,
        on_delete=models.PROTECT,
        related_name="detections",
    )

    defect_class = models.ForeignKey(
        DefectClass,
        on_delete=models.PROTECT,
        db_column="class_id",
        related_name="detections",
    )

    confidence = models.FloatField()

    x1 = models.FloatField()
    y1 = models.FloatField()
    x2 = models.FloatField()
    y2 = models.FloatField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(confidence__gte=0, confidence__lte=1),
                name="detection_confidence_range",
            ),
            models.CheckConstraint(
                condition=Q(x1__lt=F("x2"), y1__lt=F("y2")),
                name="detection_bbox_valid",
            ),
        ]

    def __str__(self):
        return f"Detection {self.detection_id}"


# 7. Lakehouse 원본 메타데이터
class LakehouseRaw(models.Model):

    raw_id = models.BigAutoField(primary_key=True)

    job = models.OneToOneField(
        InspectionJob,
        on_delete=models.PROTECT,
        related_name="raw",
    )

    object_uri = models.CharField(max_length=500)

    file_sha256 = models.CharField(
        max_length=64,
        validators=[
            RegexValidator(regex=r"\A[0-9a-fA-F]{64}\Z"),
        ],
    )

    raw_payload = models.JSONField()

    def __str__(self):
        return f"Raw {self.raw_id}"