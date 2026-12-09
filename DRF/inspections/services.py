import hashlib
import math
import requests

from django.conf import settings
from django.db import transaction

from .models import (
    InspectionJob,
    InferenceEvent,
    DetectionResult,
    DefectClass,
    LakehouseRaw,
)


# 1. Mock 추론
def mock_predict(model):
    return {
        "model_key": model.model_key,
        "inference_ms": None,
        "detections": [
            {
                "class_name": "plastic_stone_metal",
                "confidence": 0.95,
                "bbox": [100, 100, 200, 200],
            },
            {
                "class_name": "insect",
                "confidence": 0.93,
                "bbox": [300, 200, 400, 300],
            },
            {
                "class_name": "branch",
                "confidence": 0.88,
                "bbox": [500, 300, 600, 400],
            },
        ],
    }

# 실제 AI 추론
def fastapi_predict(image_path):

    url = f"{settings.AI_SERVER_URL}/predict/image"

    with image_path.open("rb") as image_file:
        response = requests.post(
            url,
            files={
                "file": (
                    image_path.name,
                    image_file,
                    "image/jpeg",
                )
            },
            timeout=settings.AI_SERVER_TIMEOUT,
        )

    response.raise_for_status()

    return response.json()

# 추론 응답 검증
def validate_prediction(payload, model):

    if not isinstance(payload, dict):
        raise ValueError("잘못된 추론 응답 형식입니다.")

    if payload.get("model_key") != model.model_key:
        raise ValueError("요청 모델과 응답 모델이 일치하지 않습니다.")

    inference_ms = payload["inference_ms"]

    if inference_ms is None:
        if model.model_key != "kimchi_mock_v1":
            raise ValueError("추론 시간이 누락되었습니다.")
    elif (
        type(inference_ms) not in (int, float)
        or not math.isfinite(inference_ms)
        or inference_ms < 0
    ):
        raise ValueError("잘못된 추론 시간입니다.")

    detections = payload.get("detections")

    if not isinstance(detections, list):
        raise ValueError("잘못된 검출 결과 형식입니다.")

    valid_classes = set(
        DefectClass.objects.values_list("class_name", flat=True)
    )

    for detection in detections:

        if not isinstance(detection, dict):
            raise ValueError("잘못된 검출 객체 형식입니다.")

        class_name = detection.get("class_name")
        confidence = detection.get("confidence")
        bbox = detection.get("bbox")

        if (
            not isinstance(class_name, str)
            or class_name not in valid_classes
            or class_name == "rubber_glove_unused"
        ):
            raise ValueError("지원하지 않는 검출 클래스입니다.")

        if (
            type(confidence) not in (int, float)
            or not math.isfinite(confidence)
            or not 0 <= confidence <= 1
        ):
            raise ValueError("잘못된 신뢰도 값입니다.")

        if (
            not isinstance(bbox, list)
            or len(bbox) != 4
            or any(
                type(v) not in (int, float)
                or not math.isfinite(v)
                for v in bbox
            )
        ):
            raise ValueError("잘못된 BBox 형식입니다.")

        x1, y1, x2, y2 = bbox

        if not (0 <= x1 < x2 and 0 <= y1 < y2):
            raise ValueError("잘못된 BBox 좌표입니다.")

# 2. 검사 결과 저장
@transaction.atomic
def save_inspection_result(job, payload, file_sha256):

    detections = [
        detection
        for detection in payload["detections"]
        if detection["confidence"] >= job.model.conf
    ]

    decision = (
        InferenceEvent.Decision.NG
        if detections
        else InferenceEvent.Decision.OK
    )

    event = InferenceEvent.objects.create(
        job=job,
        decision=decision,
        inference_ms=payload["inference_ms"],
    )

    for detection in detections:
        defect_class = DefectClass.objects.get(
            class_name=detection["class_name"]
        )

        x1, y1, x2, y2 = detection["bbox"]

        DetectionResult.objects.create(
            event=event,
            defect_class=defect_class,
            confidence=detection["confidence"],
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
        )

    LakehouseRaw.objects.create(
        job=job,
        object_uri=job.input_ref,
        file_sha256=file_sha256,
        raw_payload=payload,
    )

    job.status = InspectionJob.Status.SUCCESS
    job.error_message = None
    job.save(update_fields=["status", "error_message"])

# 3. 검사 업무 생성
def create_inspection_job(user, device, model, sample_key):

    if model.model_key not in (
        "kimchi_mock_v1",
        "kimchi_yolo_v1",
    ):
        raise ValueError("지원하지 않는 AI 모델입니다.")

    if model.model_key == "kimchi_yolo_v1":
        if model.imgsz != 1280 or not 0.25 <= model.conf <= 1:
            raise ValueError("AI 서버와 호환되지 않는 모델 설정입니다.")

    input_ref = f"samples/{sample_key}.jpg"

    job = InspectionJob.objects.create(
        user=user,
        device=device,
        model=model,
        input_ref=input_ref,
        status=InspectionJob.Status.PENDING,
    )

    return job


# 4. 검사 업무 실행
def execute_inspection(job_id):

    job = InspectionJob.objects.get(job_id=job_id)

    updated = InspectionJob.objects.filter(
        job_id=job_id,
        status=InspectionJob.Status.PENDING,
    ).update(status=InspectionJob.Status.STARTED)

    if updated == 0:
        return job

    job.status = InspectionJob.Status.STARTED

    try:
        model = job.model
        image_path = settings.BASE_DIR / job.input_ref

        file_sha256 = hashlib.sha256(
            image_path.read_bytes()
        ).hexdigest()

        if model.model_key == "kimchi_mock_v1":
            payload = mock_predict(model)

        elif model.model_key == "kimchi_yolo_v1":
            payload = fastapi_predict(image_path)

        else:
            raise ValueError("지원하지 않는 AI 모델입니다.")

        validate_prediction(payload, model)

        save_inspection_result(
            job,
            payload,
            file_sha256,
        )

    except Exception:
        job.status = InspectionJob.Status.FAILED
        job.error_message = "검사 처리 중 오류가 발생했습니다."
        job.save(update_fields=["status", "error_message"])

        raise

    return job