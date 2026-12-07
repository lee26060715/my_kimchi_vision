import pandas as pd

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Validate Silver data integrity"

    def handle(self, *args, **options):
        lakehouse_dir = settings.BASE_DIR / "lakehouse"
        bronze_dir = lakehouse_dir / "bronze"
        silver_dir = lakehouse_dir / "silver"

        datasets = {
            "inspection_jobs": "job_id",
            "inference_events": "event_id",
            "detection_results": "detection_id",
            "lakehouse_raw": "raw_id",
        }

        frames = {}
        checks = {}

        for name, pk in datasets.items():
            df = pd.read_parquet(
                silver_dir / f"{name}.parquet"
            )
            frames[name] = df

            with (bronze_dir / f"{name}.jsonl").open(
                encoding="utf-8"
            ) as file:
                bronze_count = sum(
                    1 for line in file if line.strip()
                )

            checks[f"V01 {name} count"] = (
                len(df) == bronze_count
            )

            checks[f"V02 {name} primary key"] = (
                df[pk].notna().all()
                and df[pk].is_unique
            )

        jobs = frames["inspection_jobs"]
        events = frames["inference_events"]
        detections = frames["detection_results"]
        raw = frames["lakehouse_raw"]

        # 외래키 검증
        checks["V03 Event -> Job"] = (
            events["job_id"].isin(jobs["job_id"]).all()
        )

        checks["V04 Detection -> Event"] = (
            detections["event_id"]
            .isin(events["event_id"]).all()
        )

        checks["V05 Raw -> Job"] = (
            raw["job_id"].isin(jobs["job_id"]).all()
        )

        # 검사 상태와 결과 일관성
        success_ids = set(
            jobs.loc[
                jobs["status"] == "SUCCESS", "job_id"
            ]
        )

        checks["V06 Job status consistency"] = (
            jobs["status"].isin([
                "PENDING", "STARTED",
                "SUCCESS", "FAILED",
            ]).all()
            and success_ids == set(events["job_id"])
            and success_ids == set(raw["job_id"])
        )

        # 판정값 검증
        checks["V07 Decision"] = (
            events["decision"]
            .isin(["OK", "NG", "UNKNOWN"]).all()
        )

        # 신뢰도 검증
        checks["V08 Confidence"] = (
            detections["confidence"].notna().all()
            and detections["confidence"]
            .between(0, 1).all()
        )

        # Bounding Box 검증
        checks["V09 Bounding Box"] = (
            detections[
                ["x1", "y1", "x2", "y2"]
            ].notna().all().all()
            and (detections["x1"] < detections["x2"]).all()
            and (detections["y1"] < detections["y2"]).all()
        )

        # OneToOne 관계 검증
        checks["V10 OneToOne consistency"] = (
            events["job_id"].is_unique
            and raw["job_id"].is_unique
        )

        passed = 0

        for name, result in checks.items():
            if result:
                self.stdout.write(
                    self.style.SUCCESS(f"PASS: {name}")
                )
                passed += 1
            else:
                self.stdout.write(
                    self.style.ERROR(f"FAIL: {name}")
                )

        self.stdout.write(
            f"Validation: {passed}/{len(checks)} passed"
        )

        if passed != len(checks):
            raise CommandError("Silver validation failed.")

        self.stdout.write(
            self.style.SUCCESS(
                "Silver validation completed."
            )
        )