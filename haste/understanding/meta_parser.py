"""
Extract competition metadata from description using LLM.

Responsibility: Parse text → structured CompetitionMeta
Input: Competition object from MLE-Bench
Output: CompetitionMeta
"""
import json

from haste.llm_client import call_llm

from .schemas import CompetitionMeta


class MetaParser:
    """Extract competition metadata using LLM."""

    def __init__(self, api_key: str = None):
        pass  # No API client needed — uses CLI backend

    async def parse(self, competition) -> CompetitionMeta:
        """
        Extract metadata from competition description.

        Args:
            competition: MLE-Bench competition object

        Returns:
            CompetitionMeta with extracted metadata
        """
        prompt = self._build_prompt(competition)
        response = await call_llm(prompt)
        return self._parse_response(response, competition.id)

    def _build_prompt(self, competition) -> str:
        """Build LLM prompt for metadata extraction."""
        return f"""
Extract Kaggle competition metadata and return as JSON.

Competition Description (first 2000 chars):
{competition.description[:2000]}

Grader Metric: {competition.grader.name}

Extract:
1. metric - The evaluation metric ("accuracy", "auc-roc", "rmse", etc.)
2. metric_direction - "maximize" or "minimize"
3. submission_format - Expected CSV column names/format
4. special_rules - Array of any unusual constraints or rules

Return ONLY valid JSON (no markdown, no explanation, just the JSON object):
{{
  "metric": "...",
  "metric_direction": "maximize" | "minimize",
  "submission_format": "...",
  "special_rules": ["..."]
}}

CRITICAL: Metric must be exact. Getting it wrong invalidates all experiments.
"""

    def _parse_response(self, response: str, competition_id: str) -> CompetitionMeta:
        """Parse LLM response into Pydantic model."""
        # Extract JSON from response text
        text = response.strip()
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            data = json.loads(text[start:end])
        else:
            data = json.loads(text)

        return CompetitionMeta(
            competition_id=competition_id,
            **data
        )
