# Система мониторинга веб-приложений

Учебный проект для наблюдения за доступностью веб-сайтов и базовыми системными метриками сервера. Реализованы frontend и backend, контейнеризация Docker и набор тестов.

## Возможности

- проверка CPU и оперативной памяти;
- добавление и удаление сайтов для мониторинга;
- проверка HTTP-доступности и времени ответа;
- защита от внутренних/локальных URL адресов;
- HTTP security headers и ограниченный CORS;
- автоматическое обновление данных каждые 30 секунд.

## Требования

- Docker Desktop или Docker Engine с Docker Compose;
- либо Python 3.10+ для локального запуска.

## Запуск через Docker

### Linux и Windows

```bash
docker compose up --build
```

Приложение будет доступно по адресу:

- frontend: http://localhost:8080
- API: http://localhost:8080/api/health
- Swagger: http://localhost:8080/docs

Остановка:

```bash
docker compose down
```

## Локальный запуск

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8080
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8080
```

Откройте http://localhost:8080.

## Тестирование

Запуск всех тестов:

```bash
pytest -v backend/test
```

Что проверяется:

1. `/api/health` отвечает корректно.
2. `/api/system` возвращает валидные метрики.
3. приватные и локальные адреса отклоняются.
4. неподдерживаемые URL-схемы отклоняются.
5. security headers присутствуют в ответах.
6. 100 запросов к health-endpoint обрабатываются успехом при параллельном пуле из 20 потоков.

Результаты тестов можно сохранить в отчёт:

```bash
pytest -v backend/test > tests_report/test-results.txt 2>&1
```

## Основные API endpoints

| Метод | Путь | Назначение |
|---|---|---|
| GET | `/api/health` | проверка работы API |
| GET | `/api/system` | метрики CPU и RAM |
| GET | `/api/targets` | список сайтов и результаты проверок |
| POST | `/api/targets` | добавить сайт |
| DELETE | `/api/targets/{id}` | удалить сайт |

Тело POST-запроса:

```json
{
  "name": "Google",
  "url": "https://google.com"
}
```

## Git и публикация

```bash
git init
git add .
git commit -m "Build web monitoring application"
git branch -M main
git remote add origin <URL_ВАШЕГО_REPOSITORY>
git push -u origin main
```

Если remote уже настроен, выполните только:

```bash
git add .
git commit -m "Complete project tasks"
git push
```
