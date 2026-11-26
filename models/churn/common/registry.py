from .models import ALL_MODELS


def get_models():

    return [
        model_class()
        for model_class in ALL_MODELS
    ]