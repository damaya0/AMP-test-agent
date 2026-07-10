import logging
from typing import Any

import anthropic
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from config import ANTHROPIC_API_KEY, MODEL, SYSTEM_PROMPT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("chat-agent")

if not ANTHROPIC_API_KEY:
    raise RuntimeError("ANTHROPIC_API_KEY is not set in config.py")

app = FastAPI(title="Simple Chat Agent")
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# In-memory conversation history, keyed by session_id.
sessions: dict[str, list[dict[str, Any]]] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: str
    context: Any | None = None


class ChatResponse(BaseModel):
    response: str


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    if not request.message:
        raise HTTPException(status_code=400, detail="message is required")

    history = sessions.setdefault(request.session_id, [])

    user_content = request.message
    if request.context:
        user_content = f"<context>{request.context}</context>\n\n{request.message}"

    history.append({"role": "user", "content": user_content})

    try:
        result = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=history,
        )
    except anthropic.APIError as exc:
        logger.exception("Claude API error")
        history.pop()  # don't keep a turn that never got a reply
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    reply = next((block.text for block in result.content if block.type == "text"), "")
    history.append({"role": "assistant", "content": reply})

    return ChatResponse(response=reply)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
