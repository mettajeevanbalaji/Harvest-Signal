# Architecture

```
data/source_evidence.json ─► evidence.py (load, sanitise)
                                   │
                                   ▼
   ChatPromptTemplate [SystemMessage rules + human: date, festival, <evidence>]
                                   │            chain.py
                                   ▼
                  Gemini (ChatGoogleGenerativeAI, temperature 0, JSON mode)
                                   │
                                   ▼
                          StrOutputParser ──► data/gemini_raw.txt (always saved)
                                   │
                                   ▼
        parser.py ─► schema.py (pydantic) ─► validate.py (citations, states, audit)
                                   │ pass                    │ fail (retry up to N)
                                   ▼                         ▼
   data/harvest_report.json + harvest_summary.md + state_sentiment.csv
                                   │
                                   ▼
                            signal_board.py
```

## LangChain usage

- `ChatPromptTemplate.from_messages([SystemMessage(...), ("human", ...)])` - the rules are a literal `SystemMessage` (no template parsing, so JSON braces are safe); only the human message has `{analysis_date}`, `{festival}` and `{evidence}` variables.
- LCEL chain: `prompt | ChatGoogleGenerativeAI | StrOutputParser()`, called with `chain.invoke({...})`.
- `ChatGoogleGenerativeAI(..., temperature=0, response_mime_type="application/json", max_retries, timeout)`; the key is passed as a `SecretStr`.
- The model is injectable (`run_analysis(settings, model=...)`), so tests use LangChain's `GenericFakeChatModel` instead of the network.

## Modules

| Module | Responsibility |
| --- | --- |
| `config.py` | Paths, model name, target states, `Settings` (key as `SecretStr`). |
| `errors.py` | `HarvestError` and subclasses: `ConfigError`, `EvidenceError`, `ProviderError`, `ModelOutputError`, `ReportValidationError`. |
| `io_utils.py` | Bounded reads, atomic writes, secret redaction. |
| `evidence.py` | Load the 75 sources, reject duplicates, sanitise text and URLs, truncate. |
| `prompt.py` | `SYSTEM_PROMPT` and `HUMAN_TEMPLATE`. |
| `chain.py` | Model factory, prompt template, LCEL chain. |
| `parser.py` | Fences/stray text removal and JSON extraction. |
| `schema.py` | Pydantic models and enums for the report. |
| `validate.py` | Citation and coverage checks on top of the schema. |
| `export.py` | Markdown summary and CSV (formula-injection safe). |
| `pipeline.py` | Run / reparse / validate / export orchestration with retries. |
| `cli.py`, `harvest.py` | Command line; typed errors become clear messages and exit codes (0 ok, 1 expected failure, 2 unexpected, 130 Ctrl+C). |
| `signal_board.py` | Streamlit viewer. |

## Error handling

| Failure | Exception | Behaviour |
| --- | --- | --- |
| No API key | `ConfigError` | Clear message, exit 1 |
| Missing/invalid evidence file | `EvidenceError` | Clear message, exit 1 |
| Quota, network, auth | `ProviderError` | Redacted message, no retry loop |
| Bad JSON / truncated output | `ModelOutputError` | Saved as `gemini_raw_failed_N.txt`, retried |
| Schema or citation failure | `ReportValidationError` | Every problem listed, retried |
| Anything else | generic | Redacted message; `--debug` shows traceback |
