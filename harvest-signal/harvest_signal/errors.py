"""Typed exceptions so callers can handle each failure mode separately."""

from __future__ import annotations


class HarvestError(Exception):
    """Base class for all expected, user-facing failures."""


class ConfigError(HarvestError):
    """Missing or invalid configuration (for example no API key)."""


class EvidenceError(HarvestError):
    """The evidence file is missing, too large, or malformed."""


class ProviderError(HarvestError):
    """The model API call failed (quota, network, auth, timeout...)."""


class ModelOutputError(HarvestError):
    """The model answered, but not with a usable JSON object."""


class ReportValidationError(HarvestError):
    """The JSON parsed, but failed schema or provenance checks."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("Validation failed:\n  - " + "\n  - ".join(problems))


# Failures worth asking the model to try again.
RETRYABLE = (ModelOutputError, ReportValidationError)
