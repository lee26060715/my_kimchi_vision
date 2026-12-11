from django.conf import settings


MOCK_MODEL_KEY = "kimchi_mock_v1"


def validate_ai_model(model):

    if model.model_key == MOCK_MODEL_KEY:
        return

    if model.model_key != settings.AI_MODEL_KEY:
        raise ValueError("지원하지 않는 AI 모델입니다.")

    if (
        model.imgsz != settings.AI_MODEL_IMGSZ
        or not settings.AI_MODEL_CONF <= model.conf <= 1
    ):
        raise ValueError(
            "AI 서버와 호환되지 않는 모델 설정입니다."
        )