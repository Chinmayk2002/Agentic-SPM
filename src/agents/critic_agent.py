"""Mutation-Critic Agent node.

Analyzes Debugger fault localization hypotheses across clean vs mutated code.
Detects lexical bias divergence and generates contrastive data-flow correction prompts.
"""

from typing import Dict, Any, List, Tuple
from src.spm_generator.diff_utils import get_unified_diff, get_local_ast_subtree


class CriticAgent:
    """Agent that critiques localization predictions and identifies lexical shortcut bias."""

    def detect_lexical_bias(
        self,
        code_clean: str,
        code_mutated: str,
        hyp_clean: List[Dict[str, Any]],
        hyp_mutated: List[Dict[str, Any]],
        line_mapping: Dict[int, int]  # Maps clean line -> mutated line
    ) -> Tuple[bool, str]:
        """Checks if the debugger's predictions diverge under semantic mutations.

        Returns:
            (is_biased, feedback_message)
        """
        if not hyp_clean or not hyp_mutated:
            return True, "One or both fault localization runs returned empty results."

        # Extract primary localized target lines (highest confidence)
        best_clean = sorted(hyp_clean, key=lambda x: x.get("confidence", 0.0), reverse=True)[0]
        best_mutated = sorted(hyp_mutated, key=lambda x: x.get("confidence", 0.0), reverse=True)[0]

        clean_start = best_clean.get("start_line", -1)
        mutated_start = best_mutated.get("start_line", -1)

        # Check if the mutated prediction aligns with the mapped clean prediction
        mapped_line = line_mapping.get(clean_start, -1)
        
        # If it doesn't align or the methods are different, we have a lexical bias error
        if mapped_line == -1 or abs(mutated_start - mapped_line) > 1 or best_clean.get("method") != best_mutated.get("method"):
            is_biased = True
            
            # Generate the contrastive feedback prompt
            diff_str = get_unified_diff(code_clean, code_mutated, "target_code.py")
            subtree_clean = get_local_ast_subtree(code_clean, clean_start, best_clean.get("end_line", clean_start))
            subtree_mutated = get_local_ast_subtree(code_mutated, mutated_start, best_mutated.get("end_line", mutated_start))

            feedback = (
                "CRITICAL WARNING: Lexical Bias Error Detected.\n"
                "Your fault localization changed when the source code was mutated using Semantic-Preserving Mutations (SPM).\n"
                f"- Localization on original code pointed to line {clean_start} in method '{best_clean.get('method')}'\n"
                f"- Localization on mutated code pointed to line {mutated_start} in method '{best_mutated.get('method')}'\n"
                "Both files share EXACTLY identical functional logic. The only differences are variable renames and dead code.\n\n"
                "--- CODE DIFF ---\n"
                f"{diff_str}\n"
                "-----------------\n\n"
                "--- ORIGINAL CODE BLOCK ---\n"
                f"{subtree_clean}\n"
                "---------------------------\n\n"
                "--- MUTATED CODE BLOCK ---\n"
                f"{subtree_mutated}\n"
                "--------------------------\n\n"
                "Compare these two blocks side-by-step. Map the variable bindings (e.g. how variables in the original map to variables in the mutated) "
                "and explain why the execution trace behaves identically. Reflect on this contrastive alignment and locate the true semantic fault."
            )
            return is_biased, feedback

        return False, "Hypotheses are consistent across clean and mutated variants."
