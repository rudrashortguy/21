# RSS Newsletter Compiler

Compiles RSS feeds into HTML email digests via Ollama summarization.

## Setup

```bash
pip install fastapi uvicorn feedparser jinja2 httpx pydantic apscheduler
```

## Run

```bash
uvicorn backend.main:app --reload --port 8000
```

## API

- `POST /api/compile` — accepts RSS URLs, returns HTML newsletter preview
- `GET /api/health` — health check

## Scheduling with APScheduler

Add automated delivery in `scheduler.py`:

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from backend.main import compile_newsletter

scheduler = AsyncIOScheduler()
scheduler.add_job(compile_newsletter, "cron", hour=8, args=[CompileRequest(urls=[...])])
scheduler.start()
```

## Jinja2 Templating

The `EMAIL_TEMPLATE` (email.html) supports:

- `{{ date }}` — compilation date
- `{% for item in items %}` — loops over RSS items
- `{{ item.title }}`, `{{ item.link }}`, `{{ item.summary }}`, `{{ item.source }}`

Override by placing `templates/email.html` in the project root.
