import pandas as pd

from inspections.models import AIModel
from inspections.model_utils import MOCK_MODEL_KEY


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

    # 1. Mock을 제외한 실제 AI 모델 ID 조회
    model_ids = list(
        AIModel.objects.exclude(
            model_key=MOCK_MODEL_KEY
        ).values_list("model_id", flat=True)
    )

    # 2. 실제 모델의 성공한 검사 기록 선택
    jobs = jobs.loc[
        jobs["model_id"].isin(model_ids)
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