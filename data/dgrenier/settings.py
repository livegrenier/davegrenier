"""Django settings. Everything that changes between machines comes from the environment."""

import os
from pathlib import Path

from django.utils.csp import CSP

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DEBUG_DAVE") == "1"
# without a key Django refuses to start, except while developing
SECRET_KEY = os.environ.get("SECRET_DAVE_KEY") or ("development" if DEBUG else "")

ALLOWED_HOSTS = [".davegrenier.ca", "localhost", "127.0.0.1"]
CSRF_TRUSTED_ORIGINS = ["https://*.davegrenier.ca"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# only our own files are loaded, and nothing can frame the site
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "style-src": [CSP.SELF, CSP.UNSAFE_INLINE],  # the text editor sets styles
    "img-src": [CSP.SELF, "data:", "blob:"],
    "object-src": [CSP.NONE],
    "base-uri": [CSP.NONE],
    "form-action": [CSP.SELF],
    "frame-ancestors": [CSP.NONE],
}

ROOT_URLCONF = "dgrenier.urls"
WSGI_APPLICATION = "dgrenier.wsgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

INSTALLED_APPS = [
    "django_ckeditor_5",
    "resume.apps.ResumeConfig",  # before the admin, to replace its templates
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# PostgreSQL in production, SQLite when nothing is set
DATABASES = {
    "default": {
        "ENGINE": os.environ.get("SQL_DAVE_ENGINE", "django.db.backends.sqlite3"),
        "NAME": os.environ.get("SQL_DAVE_DATABASE", BASE_DIR / "db.sqlite3"),
        "USER": os.environ.get("SQL_DAVE_USER", ""),
        "PASSWORD": os.environ.get("SQL_DAVE_PASSWORD", ""),
        "HOST": os.environ.get("SQL_DAVE_HOST", ""),
        "PORT": os.environ.get("SQL_DAVE_PORT", ""),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{name}"}
    for name in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "en"
TIME_ZONE = "UTC"
USE_TZ = True

# nginx serves both of these
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"
MEDIA_URL = "/media/"
MEDIA_ROOT = os.environ.get("MEDIA_DAVE_ROOT") or BASE_DIR / "media"

CKEDITOR_5_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
CKEDITOR_5_UPLOAD_FILE_TYPES = ["jpeg", "jpg", "png", "gif", "webp"]
CKEDITOR_5_CUSTOM_CSS = "resume/ckeditor.css"
CKEDITOR_5_CONFIGS = {
    "default": {
        "language": "en",
        # text pasted from Word or a PDF brings its own fonts and colours: drop them
        "removePlugins": [
            "Font",
            "FontColor",
            "FontBackgroundColor",
            "FontFamily",
            "FontSize",
            "Alignment",
            "Highlight",
        ],
        "toolbar": [
            *["undo", "redo", "|", "heading", "|"],
            *["bold", "italic", "underline", "strikethrough", "removeFormat", "|"],
            *["bulletedList", "numberedList", "outdent", "indent", "|"],
            *["link", "blockQuote", "horizontalLine", "insertTable", "imageUpload", "|"],
            "sourceEditing",
        ],
        "heading": {
            "options": [
                {"model": "paragraph", "title": "Paragraph", "class": "ck-heading_paragraph"},
                {"model": "heading2", "view": "h2", "title": "Heading", "class": "ck-heading_heading2"},
                {"model": "heading3", "view": "h3", "title": "Subheading", "class": "ck-heading_heading3"},
            ],
        },
        "list": {"properties": {"styles": True, "startIndex": False, "reversed": False}},
        "link": {"addTargetToExternalLinks": True, "defaultProtocol": "https://"},
        "image": {
            "toolbar": ["imageTextAlternative", "|", "linkImage"],
            "upload": {"types": CKEDITOR_5_UPLOAD_FILE_TYPES},
        },
        "table": {"contentToolbar": ["tableColumn", "tableRow", "mergeTableCells"]},
    },
}
