"""Web version of the AI companion: FastAPI backend that streams replies from Ollama."""

import json
from pathlib import Path
from typing import Literal

import httpx
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from ollama import AsyncClient, ResponseError
from pydantic import BaseModel

MODEL = "qwen3.5:4b"
PROFILE_PATH = Path(__file__).parent / "profile.json"

app = FastAPI()


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


def load_profile():
    # Read on every request, so edits apply without restarting the server.
    return json.loads(PROFILE_PATH.read_text(encoding="utf-8"))


@app.get("/api/profile")
def profile():
    data = load_profile()
    return {key: data[key] for key in ("name", "status", "avatar")}


@app.post("/api/chat")
async def chat(request: ChatRequest):
    data = load_profile()
    prompt = f"Your name is {data['name']}. {data['personality']}"
    messages = [{"role": "system", "content": prompt}]
    messages += [m.model_dump() for m in request.messages]

    async def generate():
        try:
            stream = await AsyncClient().chat(
                model=MODEL, messages=messages, stream=True, think=False
            )
            async for chunk in stream:
                yield chunk.message.content or ""
        except (ResponseError, ConnectionError, httpx.HTTPError) as error:
            yield f"[Error: {error}. Is Ollama running?]"

    return StreamingResponse(generate(), media_type="text/plain; charset=utf-8")


# Mounted last so it doesn't hide the API route.
app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True))
