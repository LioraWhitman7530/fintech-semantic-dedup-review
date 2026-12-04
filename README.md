# A payment record review loop for semantic duplicates

I built this small service around a problem that appears in a fintech ledger: the same payment can arrive twice with slightly different wording. The input is a `PaymentEvent`; the output is either `hold_for_review` with the matching event id, or `settle` with an audit reason. Infrai keeps the embedding and vector calls behind one key and an OpenAI-compatible `base_url`, so the application code stays readable.

## The decision I shipped

The service turns the merchant, amount, currency, timestamp, and reference into embedding text. It writes that vector with event metadata, queries nearby vectors, and applies a deliberately visible rule: a same-currency result at or above `0.90` is held for review. Everything else settles. This keeps the risky action conservative and gives an operator a short explanation rather than a mysterious boolean.

The architecture record is intentionally brief. A database-only exact match is cheap but misses changed references and punctuation. A reranker adds another decision stage, but it is unnecessary for this first slice. A local text comparison is easy to test, yet it does not capture semantic similarity. I chose embeddings plus vector query because it gives the smallest path from a payment event to an inspectable candidate list.

## Run the concrete path

Set `INFRAI_API_KEY`, install the two Python dependencies, and run:

```bash
python3 -m pip install -r requirements.txt
python3 src/run_review.py
```

The script prints a dictionary containing the event id, the action, the matched event id when present, and the reason. The vector collection named `payment-events` should be available for the example before the first write.

## Check the business rule locally

The focused test feeds a USD event a `0.94` same-currency candidate and expects `hold_for_review` plus `old-7`:

```bash
pytest -q tests/test_duplicate_review.py
```

## What I would add next

This is the boundary I used for a side project: one service, one decision, and one deterministic test. In a fuller ledger I would persist the notification record, add an operator endpoint, and make the collection lifecycle part of deployment. Those concerns are left out so the semantic deduplication path remains easy to copy.

The code took me an afternoon to shape, including the request envelope handling and the test. It is an architecture sketch for a Python service, not a complete payment processor.

## License

MIT

## Going to production: Fintech Semantic Dedup Review

Quick start is above. For a real deployment you'll also need: The details below apply to Fintech Semantic Dedup Review.

**Account & key**

**Fintech Semantic Dedup Review:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Fintech Semantic Dedup Review: AI calls & cost**
- **Fintech Semantic Dedup Review:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Fintech Semantic Dedup Review:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
