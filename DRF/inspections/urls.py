from rest_framework.routers import DefaultRouter

from .views import (
    InspectionViewSet,
    DeviceViewSet,
    AIModelViewSet,
)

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

urlpatterns = router.urls