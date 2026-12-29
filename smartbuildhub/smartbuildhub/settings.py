"""
Django settings for smartbuildhub project.
"""

import os
from pathlib import Path

# ✅ 1. BASE DIR
BASE_DIR = Path(__file__).resolve().parent.parent

# ✅ 2. SECURITY + DEBUG
SECRET_KEY = 'django-insecure-b-5rqz@eg7kc3p^hy4$^!jes(szk=aab)8gg%v5d1f@nox1^=j'
DEBUG = True
ALLOWED_HOSTS = []

# ✅ 3. INSTALLED APPS
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'mainapp',
    'adminapp',
    'django_extensions',
    'widget_tweaks',

]

# ✅ 4. MIDDLEWARE
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ✅ 5. ROOT URL
ROOT_URLCONF = 'smartbuildhub.urls'

# ✅ 6. TEMPLATES
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'mainapp', 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'mainapp.context_processors.homeowner_context',
                

            ],
        },
    },
]

# ✅ 7. WSGI
WSGI_APPLICATION = 'smartbuildhub.wsgi.application'

# ✅ 8. DATABASE
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ✅ 9. PASSWORD VALIDATION
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ✅ 10. INTERNATIONALIZATION
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# ✅ 11. STATIC FILES
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'mainapp', 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# ✅ 12. MEDIA FILES (✨ Important for Profile Image Upload ✨)
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# ✅ 13. AUTO FIELD
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = '/home-owners-log/'
