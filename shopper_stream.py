"""Stream chat completions, accepting ordinary JSON from non-streaming proxies."""
import json
import requests


def stream_answer(base, key, model, messages, emit):
    with requests.post(base + "/chat/completions", headers={"Authorization": f"Bearer {key}"},
                       json={"model": model, "messages": messages, "temperature": 0.2,
                             "max_tokens": 650, "stream": True},
                       stream=True, timeout=(10, 90)) as response:
        response.raise_for_status()
        if "application/json" in response.headers.get("Content-Type", "").lower():
            text = response.json()["choices"][0]["message"]["content"]
            if not text:
                raise ValueError("Empty answer")
            emit(text)
            return text, "完整返回"
        parts = []
        for line in response.iter_lines(chunk_size=64):
            if not line.startswith(b"data:"):
                continue
            data = line[5:].strip()
            if data == b"[DONE]":
                break
            event = json.loads(data)
            if "error" in event:
                raise ValueError("Stream error")
            if not event.get("choices"):
                continue
            choice = event["choices"][0]
            piece = choice.get("delta", {}).get("content")
            if piece:
                parts.append(piece)
                emit("".join(parts))
            if choice.get("finish_reason") == "stop":
                break
            if choice.get("finish_reason"):
                raise ValueError("Incomplete response")
        else:
            raise ValueError("Interrupted stream")
        if not parts:
            raise ValueError("Empty answer")
        return "".join(parts), "流式返回"
