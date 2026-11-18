"""Minimal settings to exercise the package on its own, without a host project."""

SECRET_KEY = "django-filtersmerger-tests"
DEBUG = False
USE_TZ = True
TIME_ZONE = "UTC"
LANGUAGE_CODE = "en"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django_filtersmerger",
    "tests.testapp",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {},
    }
]

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

# the filters merged by default: a test that needs others overrides the list with the settings fixture
FILTER_MERGER_CLASSES = [
    "tests.filters.ColorFilter",
    "tests.filters.SizeFilter",
]
