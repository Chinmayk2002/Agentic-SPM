"""Debugger Agent node for fault localization.

Analyzes failing test outputs and code files to output a Top-N suspicious
locations hypothesis in structured JSON format.
"""

import json
import re
from typing import Dict, Any, List, Optional
from src.agents.model_client import ModelClient


class DebuggerAgent:
    """Agent that handles reasoning-based fault localization from bug artifacts."""

    def __init__(self, client: Optional[ModelClient] = None) -> None:
        self.client = client or ModelClient()

    def generate_fault_hypothesis(
        self, 
        code: str, 
        test_trace: str, 
        file_name: str,
        n: int = 3,
        extra_feedback: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Invokes the local model to localization fault positions.

        Incorporates any historical review feedback or data-flow prompts if present.
        """
        system_prompt = (
            "You are a Senior Software Research Engineer specializing in static fault localization.\n"
            "Your task is to analyze a source file and its corresponding failing test trace to identify "
            f"the top-{n} most suspicious line ranges or methods that contain the bug.\n"
            "You must output your findings STRICTLY as a valid JSON array of objects, with NO other text before or after.\n"
            "Each object in the array must contain the following keys:\n"
            "  - 'file': the name of the source file\n"
            "  - 'method': the name of the containing function/method\n"
            "  - 'start_line': integer, the starting line number of the suspicious range (1-indexed)\n"
            "  - 'end_line': integer, the ending line number of the suspicious range (inclusive, 1-indexed)\n"
            "  - 'confidence': float between 0.0 and 1.0 indicating your certainty\n"
            "  - 'explanation': a brief explanation of why this region is likely faulty based on data and control flow.\n"
            "\n"
            "Example JSON Output Format:\n"
            "[\n"
            "  {\n"
            "    \"file\": \"main.py\",\n"
            "    \"method\": \"calculate_sum\",\n"
            "    \"start_line\": 12,\n"
            "    \"end_line\": 15,\n"
            "    \"confidence\": 0.85,\n"
            "    \"explanation\": \"Variable offset is used before assignment here.\"\n"
            "  }\n"
            "]"
        )

        user_prompt = (
            f"File Target: {file_name}\n\n"
            "--- SOURCE CODE ---\n"
            f"{self._add_line_numbers(code)}\n"
            "-------------------\n\n"
            "--- FAILING TEST TRACE ---\n"
            f"{test_trace}\n"
            "--------------------------\n\n"
        )

        if extra_feedback:
            user_prompt += (
                "--- CRITIC CONTRASTIVE ANALYSIS FEEDBACK ---\n"
                f"{extra_feedback}\n"
                "Please analyze the execution behavior using data-flow tracking rather than relying "
                "on specific lexical tokens or line indices.\n"
                "--------------------------------------------\n\n"
            )

        user_prompt += f"Provide the Top-{n} fault hypotheses in the specified JSON array format."

        response = self.client.generate_response(prompt=user_prompt, system_prompt=system_prompt)
        return self._parse_json_response(response, file_name)

    def _add_line_numbers(self, code: str) -> str:
        """Formats code with prepended line numbers to aid static reasoning."""
        lines = code.splitlines()
        return "\n".join(f"{idx + 1}: {line}" for idx, line in enumerate(lines))

    def _parse_json_response(self, raw_response: str, fallback_file: str) -> List[Dict[str, Any]]:
        """Cleans and extracts JSON array from model responses."""
        # Search for JSON block
        json_match = re.search(r"\[\s*\{.*\}\s*\]", raw_response, re.DOTALL)
        if json_match:
            raw_response = json_match.group(0)
        
        try:
            parsed = json.loads(raw_response.strip())
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass

        # Parse line-by-line fallback if JSON loading failed completely
        return [
            {
                "file": fallback_file,
                "method": "unknown",
                "start_line": 1,
                "end_line": 1,
                "confidence": 0.1,
                "explanation": f"Failed to parse model JSON. Raw: {raw_response[:100]}"
            }
        ]
