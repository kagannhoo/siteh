from app.config import get_settings


def threat_scope() -> tuple[str, str]:
    settings = get_settings()
    return settings.monitored_scope, settings.monitored_scope_code
