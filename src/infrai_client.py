"""Small Infrai boundary with envelope-first response handling."""

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

from openai import OpenAI


class InfraiError(RuntimeError):
    def __init__(self, error: Any, status: int):
        super().__init__(str(error))
        self.error = error
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")
        self.embedding_client = OpenAI(api_key=self.api_key, base_url="https://api.infrai.cc/v1")

    def embedding(self, text: str) -> list[float]:
        result = self.embedding_client.embeddings.create(model="text-embedding-3-small", input=text)
        return list(result.data[0].embedding)

    def _request(self, path: str, payload: dict[str, Any], attempts: int = 3) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        for attempt in range(attempts):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    status = response.status
                    envelope = json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                status = exc.code
                envelope = json.loads(exc.read().decode("utf-8"))
            if not envelope.get("ok"):
                raise InfraiError(envelope.get("error"), status)
            if status != 429:
                return envelope
            time.sleep(2**attempt)
        raise InfraiError({"message": "request retry budget exhausted"}, 429)

    def upsert(self, collection: str, event_id: str, embedding: list[float], metadata: dict[str, Any]) -> dict[str, Any]:
        return self._request("/v1/vector/upsert", {"collection": collection, "vectors": [{"id": event_id, "vector": embedding, "metadata": metadata}]})

    def query(self, collection: str, embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        envelope = self._request("/v1/vector/query", {"collection": collection, "embedding": embedding, "top_k": top_k, "filter": {}, "include_metadata": True})
        return envelope.get("data", [])
