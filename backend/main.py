from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import feedparser
import hashlib
import json
import os
from datetime import datetime
from typing import Optional
import httpx
from jinja2 import Template

app = FastAPI(title="RSS Newsletter Compiler")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

EMAIL_TEMPLATE = Template("""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:sans-serif;max-width:600px;margin:0 auto;padding:20px">
  <h1>Newsletter Digest</h1>
  <p style="color:#666">{{ date }}</p>
  {% for item in items %}
  <div style="margin-bottom:24px;padding-bottom:16px;border-bottom:1px solid #eee">
    <h2><a href="{{ item.link }}" style="color:#2563eb">{{ item.title }}</a></h2>
    <p style="color:#374151">{{ item.summary }}</p>
    {% if item.source %}<small style="color:#999">{{ item.source }}</small>{% endif %}
  </div>
  {% endfor %}
</body>
</html>""")

class CompileRequest(BaseModel):
    urls: list[str]

    model_config = {"json_schema_extra": {"example": {"urls": ["https://feeds.bbci.co.uk/news/rss.xml"]}}}

class CompileResponse(BaseModel):
    html: str
    items: list[dict]

STORAGE_DIR = "data"
os.makedirs(STORAGE_DIR, exist_ok=True)


async def summarize(text: str) -> str:
    payload = {"model": OLLAMA_MODEL, "prompt": f"Summarize in 2 sentences: {text}", "stream": False}
    try:
        async with httpx.AsyncClient(timeout=30) as cl:
            r = await cl.post(OLLAMA_URL, json=payload)
            r.raise_for_status()
            return r.json().get("response", text)
    except Exception:
        return text


def hash_urls(urls: list[str]) -> str:
    return hashlib.md5(json.dumps(urls, sort_keys=True).encode()).hexdigest()


@app.post("/api/compile", response_model=CompileResponse)
async def compile_newsletter(req: CompileRequest):
    if not req.urls:
        raise HTTPException(400, "At least one RSS URL required")

    items = []
    for url in req.urls:
        feed = feedparser.parse(url)
        for entry in feed.entries[:10]:
            summary = await summarize(entry.get("summary", "") or entry.get("description", ""))
            items.append({
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "summary": summary,
                "source": feed.feed.get("title", url),
            })

    html = EMAIL_TEMPLATE.render(items=items, date=datetime.now().strftime("%B %d, %Y"))
    return CompileResponse(html=html, items=items)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
