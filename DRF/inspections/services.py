import hashlib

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


# 3. 검사 업무 실행
def run_inspection(user, device, model, sample_key):

    if model.model_key != "kimchi_mock_v1":
        raise ValueError("현재는 Mock 모델만 지원합니다.")

    input_ref = f"samples/{sample_key}.jpg"
    image_path = settings.BASE_DIR / input_ref

    job = InspectionJob.objects.create(
        user=user,
        device=device,
        model=model,
        input_ref=input_ref,
        status=InspectionJob.Status.PENDING,
    )

    try:
        job.status = InspectionJob.Status.STARTED
        job.save(update_fields=["status"])

        file_sha256 = hashlib.sha256(
            image_path.read_bytes()
        ).hexdigest()

        payload = mock_predict(model)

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