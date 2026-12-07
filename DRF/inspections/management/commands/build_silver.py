import json

import pandas as pd

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Transform Bronze JSONL files into Silver Parquet files"

    def handle(self, *args, **options):
        lakehouse_dir = settings.BASE_DIR / "lakehouse"
        bronze_dir = lakehouse_dir / "bronze"
        silver_dir = lakehouse_dir / "silver"

        silver_dir.mkdir(parents=True, exist_ok=True)

        datasets = [
            "inspection_jobs",
            "inference_events",
            "detection_results",
            "lakehouse_raw",
        ]

        for name in datasets:
            source_path = bronze_dir / f"{name}.jsonl"
            target_path = silver_dir / f"{name}.parquet"

            df = pd.read_json(
                source_path,
                lines=True,
                convert_dates=False,
            )

            # ID 자료형 통일
            for column in df.columns:
                if column.endswith("_id"):
                    df[column] = df[column].astype("Int64")

            # 날짜 및 시간대 통일
            for column in ["created_at", "recorded_at"]:
                if column in df.columns:
                    df[column] = pd.to_datetime(
                        df[column],
                        utc=True,
                        errors="raise",
                    ).dt.tz_convert("Asia/Seoul")

            # 수치 자료형 통일
            for column in [
                "confidence",
                "inference_ms",
                "x1",
                "y1",
                "x2",
                "y2",
            ]:
                if column in df.columns:
                    df[column] = pd.to_numeric(
                        df[column],
                        errors="raise",
                    ).astype("Float64")

            # 중첩 JSON 데이터를 문자열로 보존
            if "raw_payload" in df.columns:
                df["raw_payload"] = df["raw_payload"].apply(
                    lambda value: json.dumps(
                        value,
                        ensure_ascii=False,
                    )
                )

            df.to_parquet(
                target_path,
                engine="pyarrow",
                index=False,
            )

            self.stdout.write(
                self.style.SUCCESS(
                    f"{name}: {len(df)} records transformed"
                )
            )

        self.stdout.write(
            self.style.SUCCESS("Silver build completed.")
        )