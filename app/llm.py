import base64
import hashlib
import json
import mimetypes
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import httpx


_agent = (None, None, None)
_api_base: str | None = None

MOCK_TOPICS = [
    {
        "topic": "payment",
        "words": ["paid", "gem", "charge", "topped up", "receipt", "payment"],
        "impact": 25,
        "what": "Purchase unusable",
        "money": True,
        "find": "await grantGems(order)",
    },
    {
        "topic": "startup",
        "words": ["logo", "black"],
        "impact": 45,
        "what": "Cannot start the game",
        "money": False,
        "find": "showScene(\"home\")",
    },
    {
        "topic": "battle",
        "words": ["battle", "match"],
        "impact": 45,
        "what": "Cannot play a match",
        "money": False,
        "find": "showScene(\"battle\")",
    },
    {
        "topic": "daily",
        "words": ["daily", "reward", "reset", "countdown", "relaunch", "reopen"],
        "impact": 15,
        "what": "A reward is delayed",
        "money": False,
        "find": "timer.start(DAY)",
    },
    {
        "topic": "settings",
        "words": ["settings", "cut off", "overflow", "letters", "label"],
        "impact": 5,
        "what": "Looks wrong, still usable",
        "money": False,
        "find": "overflow: hidden",
    },
    {
        "topic": "bridge",
        "words": ["bridge", "canyon", "falls", "drops"],
        "impact": 45,
        "what": "A race cannot be finished",
        "money": False,
        "find": "addBridge(\"canyon\"",
    },
    {
        "topic": "hud",
        "words": ["lap timer", "minimap"],
        "impact": 5,
        "what": "Looks wrong, still playable",
        "money": False,
        "find": ".lap-timer",
    },
    {
        "topic": "stock",
        "words": ["stock", "below zero", "negative", "material issue", "inventory", "minus"],
        "impact": 45,
        "what": "Inventory numbers go wrong",
        "money": False,
        "find": "inventory.deduct(materialId, quantity)",
    },
    {
        "topic": "shipment",
        "words": ["outbound", "shipment", "shipped", "delivery note", "finished goods"],
        "impact": 25,
        "what": "Customer shipments are recorded wrong",
        "money": False,
        "find": "inventory.deduct(productId",
    },
    {
        "topic": "forex",
        "words": ["exchange rate", "receivable", "invoice", "reconciliation", "usd", "sgd", "one cent", "0.01"],
        "impact": 25,
        "what": "Money is booked wrong",
        "money": True,
        "find": "Number(payment.amount) * Number(rate)",
    },
    {
        "topic": "export",
        "words": ["export", "excel", "arrival", "one day earlier", "date"],
        "impact": 5,
        "what": "A report shows the wrong date",
        "money": False,
        "find": "toISOString().slice(0, 10)",
    },
]


def mock_topic(text) -> dict | None:
    text = text.lower()
    best = None
    best_count = 0
    for topic in MOCK_TOPICS:
        count = sum(word in text for word in topic["words"])
        if count > best_count:
            best, best_count = topic, count
    return best


def set_agent(name, key=None, model=None, base_url=None):
    if name not in (None, "desktop", "api"):
        raise ValueError(f"Unknown agent: {name}")
    global _agent, _api_base
    _agent = (name, key, model)
    _api_base = base_url.strip().rstrip("/") if isinstance(base_url, str) and base_url.strip() else None


def is_mock() -> bool:
    return os.getenv("BR_MOCK") == "1" or _agent[0] is None


def _api_settings(key, model, base_url=None):
    key = key or os.getenv("OPENAI_API_KEY")
    model = model or os.getenv("BR_API_MODEL")
    base = (base_url or _api_base or os.getenv("BR_API_BASE_URL") or "").strip().rstrip("/")
    if not key:
        raise RuntimeError("Missing OpenAI API key.")
    if not model:
        raise RuntimeError("Missing OpenAI API model.")
    return key, model, base


def _api(prompt, images, key, model, base_url=""):
    if base_url and "api.openai.com" not in base_url:
        content = [{"type": "text", "text": prompt}]
        for media_type, data in images:
            encoded = base64.b64encode(data).decode("ascii")
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{media_type};base64,{encoded}"},
            })
        endpoint = base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions"
        response = httpx.post(
            endpoint,
            headers={"Authorization": f"Bearer {key}"},
            json={"model": model, "messages": [{"role": "user", "content": content if images else prompt}]},
            timeout=180,
        )
        if response.status_code != 200:
            try:
                message = response.json()["error"]["message"]
            except (ValueError, KeyError, TypeError):
                message = response.text
            raise RuntimeError(f"API returned {response.status_code}: {message}")
        msg = response.json()["choices"][0]["message"]["content"]
        if isinstance(msg, list):
            return "".join(part.get("text", "") for part in msg if isinstance(part, dict))
        return msg or ""

    content = [{"type": "input_text", "text": prompt}]
    for media_type, data in images:
        encoded = base64.b64encode(data).decode("ascii")
        content.append({
            "type": "input_image",
            "image_url": f"data:{media_type};base64,{encoded}",
        })
    response = httpx.post(
        "https://api.openai.com/v1/responses",
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "input": [{"role": "user", "content": content}]},
        timeout=180,
    )
    if response.status_code != 200:
        try:
            message = response.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = response.text
        raise RuntimeError(f"OpenAI API returned {response.status_code}: {message}")
    return "".join(
        part["text"]
        for item in response.json()["output"]
        if item["type"] == "message"
        for part in item["content"]
        if part["type"] == "output_text"
    )


def _desktop(prompt, images):
    with TemporaryDirectory() as temp:
        output = Path(temp) / "answer.txt"
        command = [
            os.getenv("CODEX_BIN") or "codex", "exec", "-s", "read-only",
            "--skip-git-repo-check", "--color", "never", "-c",
            "model_reasoning_effort=low", "-o", str(output),
        ]
        for image in images:
            command.extend(["-i", str(image)])
        subprocess.run(
            command, input=prompt, encoding="utf-8", capture_output=True,
            check=True, timeout=180,
        )
        return output.read_text(encoding="utf-8")


def check() -> None:
    name, key, model = _agent
    if name == "api" and os.getenv("BR_MOCK") != "1":
        key, model, base = _api_settings(key, model)
        _api("Reply with the single word OK.", [], key, model, base)


def _ask(prompt, images, *, parse_json=False):
    name, key, model = _agent
    if name is None or os.getenv("BR_MOCK") == "1":
        raise RuntimeError("The mock agent does not accept prompts.")

    base = ""
    if name == "api":
        key, model, base = _api_settings(key, model)
    else:
        model = None

    image_data = [
        (mimetypes.guess_type(image)[0] or "image/png", Path(image).read_bytes())
        for image in images
    ]
    signature = [
        name, model, base, prompt,
        [(mime, hashlib.sha256(data).hexdigest()) for mime, data in image_data],
    ]
    digest = hashlib.sha256(json.dumps(signature).encode("utf-8")).hexdigest()
    cache = Path(os.getenv("BR_STATE", "state")) / "cache" / f"{digest}.txt"

    try:
        answer = cache.read_text(encoding="utf-8")
        return json.loads(answer) if parse_json else answer
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    attempts = 2 if parse_json else 1
    for attempt in range(attempts):
        if name == "api":
            answer = _api(prompt, image_data, key, model, base)
        else:
            answer = _desktop(prompt, images)
        try:
            result = json.loads(answer) if parse_json else answer
        except json.JSONDecodeError:
            if attempt + 1 == attempts:
                raise
            continue
        break

    cache.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache.parent) as temp:
        pending = Path(temp) / cache.name
        pending.write_text(answer, encoding="utf-8", newline="")
        pending.replace(cache)
    return result


def ask(prompt, images=[]) -> str:
    return _ask(prompt, images)


def ask_json(prompt, images=[]):
    return _ask(f"{prompt}\nReply with JSON only.", images, parse_json=True)
