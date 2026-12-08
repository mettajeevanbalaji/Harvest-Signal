# Security notes

| Risk | Mitigation | Where |
| --- | --- | --- |
| API key leaked in code or git | Key read from `.env` / environment only; `.env` is git-ignored; template in `examples/.env.example`. | `config.py`, `.gitignore` |
| API key leaked in logs or errors | Stored as pydantic `SecretStr` (masked in `repr`); provider errors are passed through `redact()`, which also strips anything shaped like a Google key; the original SDK exception is not chained into output. | `config.py`, `io_utils.py`, `pipeline.py` |
| **Prompt injection** from scraped web pages | Instructions live in a literal `SystemMessage`; evidence goes only into the human message inside `<evidence>` tags; the system prompt says to treat it as data and ignore embedded instructions; page text cannot close the `</evidence>` wrapper; control characters are stripped. | `chain.py`, `prompt.py`, `evidence.py` |
| Hallucinated citations | Every cited source ID must exist in the evidence file; every source must be assessed exactly once. | `validate.py` |
| Malformed or malicious model output | Strict pydantic schema with enums; `extra` keys are tolerated but never executed. No `eval`, `pickle` or shell calls anywhere. | `schema.py` |
| Corrupt or half-written report | Atomic writes (temp file + `os.replace`); the report is written only after validation passes, so a failed run never replaces a good one. | `io_utils.py`, `pipeline.py` |
| Oversized input files | Evidence, report and upload reads are size-bounded (25 MB; 5 MB for dashboard uploads). | `io_utils.py`, `signal_board.py` |
| Unsafe URLs in evidence | Only `http` / `https` URLs are forwarded to the model. | `evidence.py` |
| CSV formula injection | Cells beginning with `=`, `+`, `-` or `@` are prefixed with `'` in exports. | `export.py` |
| XSS in dashboard | Streamlit escapes HTML by default; the app never enables `unsafe_allow_html`. | `signal_board.py` |
| Dependency risk | Version ranges bounded in `requirements.txt`; `bandit` and `ruff` (with the `S` security rules) run in the dev toolchain. | `pyproject.toml` |

## Checks

```bash
bandit -q -r harvest_signal harvest.py signal_board.py
ruff check .
```

## Limits

Prompt-injection defences reduce, but cannot eliminate, the risk with any language model. That is why the output is validated structurally and by citation, and why the report should be reviewed before decisions are based on it. The `.env` file is only as private as your machine; do not share or commit it.
