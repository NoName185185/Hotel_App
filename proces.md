# Hotel Booking App — Инструкция по разворачиванию проекта

## Структура проекта

```
hotel_booking/
├── backend/
│   ├── hotel/                  <- приложение (models.py, views.py, urls.py, forms.py, admin.py)
│   ├── backend/                <- конфиг Django (settings.py, urls.py, wsgi.py)
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   ├── images/                 <- фото номеров (статика, из предоставленных assets)
│   └── templates/
│       ├── base.html           <- общий layout: навигация, подключение css/js
│       ├── register.html
│       ├── login.html
│       ├── rooms.html
│       └── profile.html
├── media/
│   └── avatars/                 <- сюда сохраняются загруженные аватарки
└── venv/
```

## Шаг 1 — Создай папку и виртуальное окружение

Windows:
```cmd
mkdir hotel_booking
cd hotel_booking
python -m venv venv
venv\Scripts\activate
```

## Шаг 2 — Установи пакеты

```bash
cd backend
pip install -r requirements.txt
```

**requirements.txt:**
```
django==6.0.5
psycopg2==2.9.12
pillow==12.2.0
```

Описание библиотек:

- **django** — фреймворк: ORM, маршрутизация, шаблоны, аутентификация через сессии «из коробки» (логин/логаут без сторонних пакетов).
- **psycopg2** — драйвер PostgreSQL. Если при установке возникнут проблемы с системными библиотеками PostgreSQL — замени на `psycopg2-binary` той же версии, для учебного проекта это нормально.
- **pillow** — нужен для `ImageField` (фото номеров и аватарки пользователей).

! По сравнению с исходной инструкцией убраны `djangorestframework`, `rest_framework.authtoken` и `django-cors-headers` — задание описывает MPA с обработкой обычных HTML-форм, отдельный REST API и CORS не требуются.

## Шаг 3 — Создай проект и приложение

! Команды выполняются из папки backend/

```bash
cd backend
django-admin startproject backend .
python manage.py startapp hotel
```

## Шаг 4 — Создай БД в PostgreSQL (через pgAdmin или psql)

```sql
CREATE DATABASE hotel_db;
CREATE USER hotel_user WITH PASSWORD 'hotel_password';
GRANT ALL PRIVILEGES ON DATABASE hotel_db TO hotel_user;
```

## Шаг 5 — Настрой backend/backend/settings.py

### 5.1 Путь к фронтенду

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent   # <- корень проекта (hotel_booking/)
```

### 5.2 PostgreSQL

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'hotel_db',
        'USER': 'hotel_user',
        'PASSWORD': 'hotel_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5.3 INSTALLED_APPS

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'hotel',   # <- наше приложение
]
```

MIDDLEWARE оставь таким, как создал `startproject` — `CorsMiddleware` добавлять не нужно.

### 5.4 Шаблоны, статика, медиа

```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [ROOT_DIR / 'frontend' / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

STATIC_URL = '/static/'
STATICFILES_DIRS = [
    ROOT_DIR / 'frontend',
]

MEDIA_URL = '/media/'
MEDIA_ROOT = ROOT_DIR / 'media'
```

Фото номеров из предоставленных assets кладём в `frontend/images/` — благодаря `STATICFILES_DIRS` они доступны в шаблонах как `{% static 'images/room1.jpg' %}`. Загруженные пользователями аватарки Django сохранит в `media/avatars/` и отдаст по `MEDIA_URL`.

### 5.5 Модель пользователя

```python
# Указать ДО первого migrate!
AUTH_USER_MODEL = 'hotel.User'
```

Спецификация требует таблицу `users` с полями `full_name` и `avatar_path`, которых нет в стандартной модели Django. На следующем шаге создадим свою модель `User` (наследник `AbstractUser`) в `hotel/models.py` и укажем её здесь. Авторизация остаётся на стандартных Django-сессиях — ни DRF, ни токены не нужны.

### 5.6 Остальные настройки

```python
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Asia/Almaty'

LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
```

`/` — главная страница со списком номеров (rooms.html); точные пути уточним в `hotel/urls.py`.

## Шаг 6 — Подключи маршруты в backend/backend/urls.py

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('hotel.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

! Без `static(...)` для MEDIA_URL загруженные аватарки не будут открываться в браузере.

## Шаг 7 — Создай нужные папки

Linux / macOS:
```bash
mkdir -p frontend/templates frontend/css frontend/js frontend/images
mkdir -p media/avatars
```

Windows:
```cmd
mkdir frontend\templates frontend\css frontend\js frontend\images
mkdir media\avatars
```

## Шаг 8 — Миграции и суперпользователь

! Выполняется ПОСЛЕ написания models.py — `AUTH_USER_MODEL` указывает на модель `hotel.User`, которой пока не существует.

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

После запуска:
- `http://127.0.0.1:8000/` — главная (список номеров)
- `http://127.0.0.1:8000/admin/` — админка (можно добавлять номера вручную вместо seed.sql)
- `http://127.0.0.1:8000/login/`, `/register/`, `/profile/` — остальные страницы