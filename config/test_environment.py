import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase
from dotenv import dotenv_values

from config.environment import load_environment
from scripts.init_env import initialize_env


class EnvironmentTests(SimpleTestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.base_dir = Path(directory.name)
        self.path = self.base_dir / ".env.local"
        environment = patch.dict(os.environ, {}, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def test_initialization_creates_unique_private_keys(self):
        self.assertTrue(initialize_env(self.path))
        key = dotenv_values(self.path)["DJANGO_SECRET_KEY"]
        self.assertGreaterEqual(len(key), 64)
        second = self.base_dir / ".env.other"
        self.assertTrue(initialize_env(second))
        self.assertNotEqual(key, dotenv_values(second)["DJANGO_SECRET_KEY"])
        if os.name == "posix":
            self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_initialization_leaves_existing_files_unchanged(self):
        for content in ("", "DJANGO_SECRET_KEY=existing-test-key\nCUSTOM=value\n"):
            with self.subTest(content=bool(content)):
                self.path.write_text(content)
                self.assertFalse(initialize_env(self.path))
                self.assertEqual(self.path.read_text(), content)

    def test_development_loads_local_file(self):
        initialize_env(self.path)
        environment, key = load_environment(self.base_dir)
        self.assertEqual(environment, "development")
        self.assertEqual(key, dotenv_values(self.path)["DJANGO_SECRET_KEY"])
        self.assertIn("localhost", os.environ["DJANGO_ALLOWED_HOSTS"])

    def test_environment_variables_override_file_values(self):
        initialize_env(self.path)
        os.environ["DJANGO_SECRET_KEY"] = "injected-test-key"
        os.environ["DJANGO_ALLOWED_HOSTS"] = "injected.example"
        self.assertEqual(load_environment(self.base_dir)[1], "injected-test-key")
        self.assertEqual(os.environ["DJANGO_ALLOWED_HOSTS"], "injected.example")

    def test_production_ignores_local_file(self):
        initialize_env(self.path)
        os.environ["DJANGO_ENV"] = "production"
        os.environ["DJANGO_SECRET_KEY"] = "production-test-key"
        self.assertEqual(load_environment(self.base_dir), ("production", "production-test-key"))
        self.assertNotIn("DJANGO_ALLOWED_HOSTS", os.environ)

    def test_production_cannot_fall_back_to_local_key(self):
        initialize_env(self.path)
        os.environ["DJANGO_ENV"] = "production"
        with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_SECRET_KEY is required"):
            load_environment(self.base_dir)

    def test_missing_or_empty_key_is_rejected(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_SECRET_KEY is required"):
            load_environment(self.base_dir)
        initialize_env(self.path)
        for key in ("", "   "):
            with self.subTest(key=repr(key)):
                os.environ["DJANGO_SECRET_KEY"] = key
                with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_SECRET_KEY is required"):
                    load_environment(self.base_dir)

    def test_unknown_environment_is_rejected(self):
        os.environ["DJANGO_ENV"] = "prodution"
        with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_ENV must be"):
            load_environment(self.base_dir)

    def test_secret_is_not_interpolated(self):
        self.path.write_text('DJANGO_SECRET_KEY="literal-${UNSET_VALUE}-test-key"\n')
        self.assertEqual(load_environment(self.base_dir)[1], "literal-${UNSET_VALUE}-test-key")
