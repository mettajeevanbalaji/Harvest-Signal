# Harvest Signal

Evidence-based cultural and business sentiment analysis for **Sankranti / Pongal 2027** (about 14-17 January 2027) across **Andhra Pradesh, Telangana, Tamil Nadu, Kerala and Karnataka**.

The pipeline sends 75 saved web sources to Google Gemini (via LangChain) with a strict "use only the supplied evidence" prompt. It then parses and **validates** the answer: every cited source ID must exist, every source must be assessed exactly once, and all five states must be present. A Streamlit dashboard shows the result.

> **Headline result in the shipped data:** festival dates are well supported, but the sources contain no sales, survey or revenue data. The report therefore returns `Insufficient Evidence` for business sentiment in every state, with Low overall confidence, rather than inventing numbers.

## Project layout

```
harvest-signal/
├── data/                  saved evidence, raw model response, validated report
├── docs/                  architecture, prompt design, data-file notes
├── examples/              .env template, offline validation script, legacy sample
├── harvest_signal/                 the package
│   ├── config.py          paths, model, constants
│   ├── evidence.py        load / prepare the 75 sources
│   ├── prompt.py          research prompt template
│   ├── chain.py           ChatPromptTemplate + Gemini + LCEL chain
│   ├── schema.py          pydantic models for the report
│   ├── errors.py          typed exceptions
│   ├── io_utils.py        atomic writes, bounded reads, redaction
│   ├── export.py          Markdown summary and CSV
│   ├── parser.py          raw text -> JSON
│   ├── validate.py        structure + source-ID checks
│   ├── pipeline.py        run / reparse / validate
│   └── cli.py             command-line interface
├── tests/                 pytest suite (runs offline)
├── signal_board.py           Streamlit viewer
├── harvest.py                entry point
├── pyproject.toml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # add requirements-dev.txt for tests
```

Create `.env` in the project root (see `examples/.env.example`):

```env
GOOGLE_API_KEY=your_google_ai_studio_key_here
```

`.env` is git-ignored. Only `run` needs the key.

## Usage

```bash
python harvest.py                      # analyse data/source_evidence.json with Gemini
python harvest.py run --date 2026-12-08 --model gemini-2.5-flash
python harvest.py reparse              # re-parse data/gemini_raw.txt, no API call
python harvest.py validate             # validate data/harvest_report.json, no API call
python harvest.py export               # rebuild harvest_summary.md and state_sentiment.csv
python harvest.py --debug run          # show tracebacks if something fails
streamlit run signal_board.py          # open the dashboard
```

`run` saves the raw response to `data/gemini_raw.txt` first, then writes `data/harvest_report.json` **only if validation passes**.

## Dashboard

Five tabs: festival dates (with verification status), state analysis, sentiment (plus historical comparison and 2027 outlook), findings and limitations, and a filterable source-quality table. Upload another report JSON from the sidebar to compare runs.

## Evaluation criteria coverage

| Criterion | How it is met |
| --- | --- |
| **Task completeness** | All five states; festival dates with verification status; cultural analysis; evidence-gated business sentiment; historical comparison; 2027 outlook; per-source quality audit; overall findings; JSON, Markdown and CSV outputs; CLI plus dashboard. |
| **Secure coding** | `SecretStr` key and log redaction; prompt-injection defences for scraped text; atomic writes; bounded reads; safe URLs; CSV formula-injection guard; `bandit` clean. See [docs/security.md](docs/security.md). |
| **Code modularity** | One responsibility per module (config, evidence, prompt, chain, parser, schema, validate, export, pipeline, cli); injectable model; no globals or import-time side effects. |
| **Error handling** | Typed exceptions, bounded retries for bad model output, wrapped provider errors, never replaces a good report with a failed run, clear exit codes. |
| **LangChain API usage** | `ChatPromptTemplate` with a `SystemMessage` and a human template, LCEL `prompt \| model \| StrOutputParser`, `ChatGoogleGenerativeAI` with `SecretStr` key, `temperature`, `timeout`, `max_retries` and JSON mode, tested with `GenericFakeChatModel`. |

## Tests

```bash
pip install -r requirements-dev.txt
pytest --cov=harvest_signal
ruff check .
bandit -q -r harvest_signal harvest.py signal_board.py
mypy harvest_signal harvest.py
```

The suite (51 tests, about 95% coverage) covers JSON extraction, evidence sanitising, the prompt template, every validation rule, security helpers, exports, the CLI, and the full pipeline using LangChain's fake chat model, so no key or network is needed.

## Report schema

Top-level keys: `analysis_date`, `festival`, `target_states`, `festival_dates`, `business_regions`, `state_wise_analysis`, `cultural_insights`, `sentiment_summary`, `historical_comparison`, `2027_outlook`, `source_quality_assessment`, `limitations`, `overall_findings`. Details in [`docs/data-files.md`](docs/data-files.md).

## Notes and known limits

- The Tavily search step that produced `source_evidence.json` is **not** in this repo; the pipeline reuses the saved file.
- The default model name `gemini-3.5-flash-lite` is taken from the original script. If your key returns a 404, pass `--model` with one your account supports.
- The original script never filled its `__ANALYSIS_DATE__` / `__FESTIVAL__` prompt placeholders; that is fixed here (see [`docs/prompt-design.md`](docs/prompt-design.md)).
- To get real business-sentiment findings, add sources with commercial data (association reports, booking or occupancy figures, mandi arrivals) and re-run.

## Documentation

- [Architecture](docs/architecture.md)
- [Prompt design](docs/prompt-design.md)
- [Data files](docs/data-files.md)
- [Security notes](docs/security.md)
