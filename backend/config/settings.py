# ─────────────────────────────────────────────
# SETTINGS — Django project configuration
# ─────────────────────────────────────────────

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-secret-key")
DEBUG = os.getenv("DEBUG", "True") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")


# ─────────────────────────────────────────────
# INSTALLED APPS
# ─────────────────────────────────────────────

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "guests",
    "messaging",
    "api",
    "audit",
]


# ─────────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────────

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"


# ─────────────────────────────────────────────
# DATABASE — SQLite for dev, swap for prod
# ─────────────────────────────────────────────

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# ─────────────────────────────────────────────
# TEMPLATES
# ─────────────────────────────────────────────

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ─────────────────────────────────────────────
# REST FRAMEWORK
# ─────────────────────────────────────────────

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
}


# ─────────────────────────────────────────────
# CORS — allow Streamlit frontend
# ─────────────────────────────────────────────

CORS_ALLOW_ALL_ORIGINS = True


# ─────────────────────────────────────────────
# EMAIL — SendGrid config
# ─────────────────────────────────────────────

SENDGRID_API_KEY    = os.getenv("SENDGRID_API_KEY", "")
DEFAULT_FROM_EMAIL  = os.getenv("DEFAULT_FROM_EMAIL", "planorama@example.com")
SIMULATE_EMAIL      = os.getenv("SIMULATE_EMAIL", "True") == "True"


# ─────────────────────────────────────────────
# LLM — Anthropic / OpenAI key
# ─────────────────────────────────────────────

LLM_PROVIDER   = os.getenv("LLM_PROVIDER", "anthropic")
ANTHROPIC_KEY  = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_KEY     = os.getenv("OPENAI_API_KEY", "")


# ─────────────────────────────────────────────
# MISC
# ─────────────────────────────────────────────

LANGUAGE_CODE       = "en-us"
TIME_ZONE           = "Asia/Kolkata"
USE_I18N            = True
USE_TZ              = True
STATIC_URL          = "/static/"
DEFAULT_AUTO_FIELD  = "django.db.models.BigAutoField"
WSGI_APPLICATION    = "config.wsgi.application"