import os

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv


def load_environment(base_dir):
    environment = os.environ.get("DJANGO_ENV", "development")
    if environment not in {"development", "production"}:
        raise ImproperlyConfigured("DJANGO_ENV must be development or production.")

    if environment == "development":
        load_dotenv(base_dir / ".env.local", override=False, interpolate=False)

    secret_key = os.environ.get("DJANGO_SECRET_KEY")
    if not secret_key or not secret_key.strip():
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY is required. Run make init-env for local development "
            "or inject the key through the deployment environment."
        )

    return environment, secret_key
