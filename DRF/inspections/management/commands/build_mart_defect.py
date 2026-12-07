import pandas as pd

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from inspections.models import DefectClass


class Command(BaseCommand):
    help = "Build defect type statistics"

    def handle(self, *args, **options):
        lakehouse_dir = settings.BASE_DIR / "lakehouse"
        silver_dir = lakehouse_dir / "silver"
        gold_dir = lakehouse_dir / "gold"

        gold_dir.mkdir(parents=True, exist_ok=True)

        # 1. Silver 데이터 읽기
        events = pd.read_parquet(
            silver_dir / "inference_events.parquet"
        )

        detections = pd.read_parquet(
            silver_dir / "detection_results.parquet"
        )

        # 2. 결함 유형 정보 조회
        classes = pd.DataFrame(
            list(
                DefectClass.objects.values(
                    "class_id",
                    "class_name",
                )
            ),
            columns=["class_id", "class_name"],
        )

        classes["class_id"] = (
            classes["class_id"].astype("Int64")
        )

        # 3. 검사 날짜 추출
        events["date"] = (
            events["recorded_at"]
            .dt.strftime("%Y-%m-%d")
        )

        # 4. 검출 데이터와 검사 날짜 결합
        merged = detections.merge(
            events[["event_id", "date"]],
            on="event_id",
            how="left",
            validate="many_to_one",
        )

        # 5. 결함 유형 ID 컬럼명 통일
        merged = merged.rename(
            columns={"defect_class_id": "class_id"}
        )

        # 6. 결함 유형 이름 연결
        merged = merged.merge(
            classes,
            on="class_id",
            how="left",
            validate="many_to_one",
        )

        # 7. 참조 데이터 검증
        if merged[["date", "class_name"]].isna().any().any():
            raise CommandError(
                "Missing event date or defect class."
            )

        # 8. 날짜 및 결함 유형별 집계
        defect = merged.groupby(
            ["date", "class_id", "class_name"],
            as_index=False,
        ).agg(
            detection_count=("detection_id", "count")
        )

        defect = defect.sort_values(
            ["date", "class_id"]
        )

        # 9. Gold Layer 저장
        target_path = gold_dir / "mart_defect.parquet"

        defect.to_parquet(
            target_path,
            engine="pyarrow",
            index=False,
        )

        self.stdout.write(
            defect.to_string(index=False)
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Defect Mart: {len(defect)} records generated"
            )
        )