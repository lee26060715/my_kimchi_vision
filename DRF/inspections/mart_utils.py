import pandas as pd

from inspections.models import AIModel


def load_operational_data(silver_dir):
    jobs = pd.read_parquet(
        silver_dir / "inspection_jobs.parquet"
    )

    events = pd.read_parquet(
        silver_dir / "inference_events.parquet"
    )

    detections = pd.read_parquet(
        silver_dir / "detection_results.parquet"
    )

    # 1. 실제 YOLO 모델 ID 조회
    model = AIModel.objects.get(
        model_key="kimchi_yolo_v1"
    )

    # 2. 실제 모델의 성공한 검사 기록 선택
    jobs = jobs.loc[
        (jobs["model_id"] == model.model_id)
        & (jobs["status"] == "SUCCESS")
    ]

    # 3. 해당 검사의 Event 선택
    events = events.loc[
        events["job_id"].isin(jobs["job_id"])
    ].copy()

    # 4. 해당 Event의 Detection 선택
    detections = detections.loc[
        detections["event_id"].isin(events["event_id"])
    ].copy()

    return events, detections