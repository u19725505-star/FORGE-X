class ModelNotConfiguredError(RuntimeError):
    pass


class Agent:
    """Explicit model boundary. No implicit provider or fallback is allowed."""

    def __init__(self, model_config: dict):
        self.model_config = model_config
        if model_config.get("models") or model_config.get("default_model") is not None:
            raise ValueError("Initial baseline requires an empty model configuration")

    def run(self, *_args, **_kwargs):
        raise ModelNotConfiguredError(
            "No model is selected. Configure and approve an adapter before inference."
        )
