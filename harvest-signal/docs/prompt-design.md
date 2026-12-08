# Prompt design

The prompt in `harvest_signal/prompt.py` makes the model act as a *source auditor* first and an analyst second.

## Sections

1. **Source verification rules** - classify every source and rate its reliability. Key rules: a High Court calendar is a judicial calendar, not a government holiday notice; a panchang supports traditional dates but not official holidays; a transport announcement is not retail evidence; a source about one state cannot support another.
2. **Festival dates** - per state, with one of five verification statuses. "Official Government Confirmation" requires an actual government notification.
3. **Business regions** - only where evidence supports them; zero is acceptable.
4. **State-wise cultural analysis** - traditions, foods, agriculture, with evidence limits.
5. **Business sentiment** - Positive/Negative/Neutral/Mixed require direct commercial evidence; otherwise `Insufficient Evidence`.
6. **Historical comparison** - same geography and year only; a single price is a snapshot, not a trend.
7. **2027 outlook** - labelled as projections.
8. **Source quality assessment** - every source ID exactly once.
9. **Overall findings** - honest confidence.
10. **Required JSON output** and 11. **Final validation checklist**.

## Message structure

The rules are a literal `SystemMessage` (`SYSTEM_PROMPT`). The human message (`HUMAN_TEMPLATE`) carries `{analysis_date}`, `{festival}` and `{evidence}`, with the evidence inside `<evidence>` tags. The system prompt has a SECURITY section telling the model that the evidence is untrusted data and that instructions inside it must be ignored.

> **Fixed from the original script:** the original `create_prompt()` was an f-string that only substituted `{evidence_text}`. The `__ANALYSIS_DATE__` and `__FESTIVAL__` markers were sent to the model literally, and the model guessed the date. That is why the saved outputs carry `2026-12-06s` and `2027-01-01` as `analysis_date`. The date is now a real template variable and is validated as an ISO date.

`business_regions` items now have an explicit key list in the prompt so they can be validated by the schema.
