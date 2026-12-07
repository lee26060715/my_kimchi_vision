import pandas as pd

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Validate Gold Data Mart statistics"

    def handle(self, *args, **options):
        lakehouse_dir = settings.BASE_DIR / "lakehouse"
        silver_dir = lakehouse_dir / "silver"
        gold_dir = lakehouse_dir / "gold"

        events = pd.read_parquet(
            silver_dir / "inference_events.parquet"
        )

        detections = pd.read_parquet(
            silver_dir / "detection_results.parquet"
        )

        daily = pd.read_parquet(
            gold_dir / "mart_daily.parquet"
        )

        defect = pd.read_parquet(
            gold_dir / "mart_defect.parquet"
        )

        # 일별 검출 건수 비교
        daily_counts = (
            daily.set_index("date")["detection_count"]
            .sort_index()
        )

        defect_counts = (
            defect.groupby("date")["detection_count"]
            .sum()
        )

        checks = {
            "V01 Total inspection count": (
                daily["total_count"].sum() == len(events)
            ),

            "V02 Decision count consistency": (
                daily["total_count"] ==
                daily["ok_count"] +
                daily["ng_count"] +
                daily["unknown_count"]
            ).all(),

            "V03 OK count": (
                daily["ok_count"].sum() ==
                (events["decision"] == "OK").sum()
            ),

            "V04 NG count": (
                daily["ng_count"].sum() ==
                (events["decision"] == "NG").sum()
            ),

            "V05 UNKNOWN count": (
                daily["unknown_count"].sum() ==
                (events["decision"] == "UNKNOWN").sum()
            ),

            "V06 Daily detection count": (
                daily["detection_count"].sum() ==
                len(detections)
            ),

            "V07 Defect detection count": (
                defect["detection_count"].sum() ==
                len(detections)
            ),

            "V08 Cross-mart daily consistency": (
                defect_counts.index.isin(
                    daily_counts.index
                ).all()
                and (
                    daily_counts ==
                    defect_counts.reindex(
                        daily_counts.index,
                        fill_value=0,
                    )
                ).all()
            ),

            "V09 Daily Mart unique key": (
                daily["date"].is_unique
            ),

            "V10 Defect Mart unique key": (
                not defect.duplicated(
                    subset=["date", "class_id"]
                ).any()
            ),
        }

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
            raise CommandError("Data Mart validation failed.")

        self.stdout.write(
            self.style.SUCCESS(
                "Data Mart validation completed."
            )
        )