import os
from pathlib import Path
import secrets


def initialize_env(path):
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False

    with os.fdopen(descriptor, "w", encoding="utf-8") as env_file:
        env_file.write(
            "# Local development only. Do not commit this file.\n"
            f"DJANGO_SECRET_KEY={secrets.token_urlsafe(48)}\n"
            "DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,[::1]\n"
        )
    return True


def main():
    if os.environ.get("DJANGO_ENV", "development") != "development":
        raise SystemExit("Local environment initialization is for development only.")

    path = Path(__file__).resolve().parent.parent / ".env.local"
    if initialize_env(path):
        print("Created .env.local with a generated development key.")
    else:
        print(".env.local already exists; left unchanged.")


if __name__ == "__main__":
    main()
