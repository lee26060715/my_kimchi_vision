from rest_framework.routers import DefaultRouter

from django.urls import path
from .views import DailyStatisticsView

from .views import (
    InspectionViewSet,
    DeviceViewSet,
    AIModelViewSet,
)

from .views import DefectStatisticsView

router = DefaultRouter()

router.register(
    "inspections",
    InspectionViewSet,
    basename="inspection",
)

router.register(
    "devices",
    DeviceViewSet,
    basename="device",
)

router.register(
    "ai-models",
    AIModelViewSet,
    basename="ai-model",
)

urlpatterns = [
    path(
        "statistics/daily/",
        DailyStatisticsView.as_view(),
        name="statistics-daily",
    ),
    path(
        "statistics/defects/",
        DefectStatisticsView.as_view(),
        name="statistics-defects",
    ),
] + router.urls