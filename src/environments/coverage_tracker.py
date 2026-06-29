"""Statement-level Coverage Tracker and SBFL Engine.

Tracks line execution coverage of target python files during test execution
and calculates statistical SBFL metrics (Ochiai, Tarantula).
"""

import sys
import os
import importlib.util
from typing import Dict, Set, List, Tuple, Any


class CoverageTracker:
    """Uses sys.settrace to track line-level code coverage during execution."""

    def __init__(self, target_file_path: str) -> None:
        self.target_file_path = os.path.abspath(target_file_path)
        self.target_filename = os.path.basename(self.target_file_path)
        self.executed_lines: Set[int] = set()

    def _trace_lines(self, frame: Any, event: str, arg: Any) -> Any:
        if event == "line":
            co_file = os.path.abspath(frame.f_code.co_filename)
            if co_file == self.target_file_path:
                self.executed_lines.add(frame.f_lineno)
        return self._trace_lines

    def execute_and_collect_runs(self, test_file_path: str) -> List[Dict[str, Any]]:
        """Executes each test function in the file independently and records coverage and outcome."""
        runs = []
        
        spec = importlib.util.spec_from_file_location("dynamic_test", test_file_path)
        if spec is None or spec.loader is None:
            return runs
            
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as e:
            # If importing itself fails, return empty runs
            return runs

        # Find all test functions
        test_funcs = [attr_name for attr_name in dir(module) if attr_name.startswith("test_")]
        
        for func_name in sorted(test_funcs):
            test_func = getattr(module, func_name)
            
            # Start tracing
            self.executed_lines.clear()
            sys.settrace(self._trace_lines)
            
            passed = True
            try:
                test_func()
            except Exception:
                passed = False
            finally:
                sys.settrace(None)
                
            runs.append({
                "test_name": func_name,
                "covered_lines": set(self.executed_lines),
                "passed": passed
            })
            
        return runs


class SBFLEngine:
    """Computes Ochiai and Tarantula coefficients based on test coverage sets."""

    def compute_coefficients(
        self,
        total_lines: int,
        test_runs: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Calculates Ochiai and Tarantula scores for all lines in the file."""
        total_failed = sum(1 for run in test_runs if not run["passed"])
        total_passed = sum(1 for run in test_runs if run["passed"])
        
        scores = []
        for line in range(1, total_lines + 1):
            n_cf = sum(1 for run in test_runs if line in run["covered_lines"] and not run["passed"])
            n_cs = sum(1 for run in test_runs if line in run["covered_lines"] and run["passed"])
            n_uf = total_failed - n_cf
            n_us = total_passed - n_cs
            
            # 1. Ochiai coefficient calculation
            # Ochiai = n_cf / sqrt((n_cf + n_uf) * (n_cf + n_cs))
            denom_ochiai = math_sqrt((n_cf + n_uf) * (n_cf + n_cs))
            ochiai = (n_cf / denom_ochiai) if denom_ochiai > 0 else 0.0
            
            # 2. Tarantula coefficient calculation
            # Tarantula = (n_cf / total_failed) / ((n_cf / total_failed) + (n_cs / total_passed))
            rate_fail = (n_cf / total_failed) if total_failed > 0 else 0.0
            rate_pass = (n_cs / total_passed) if total_passed > 0 else 0.0
            denom_tarantula = rate_fail + rate_pass
            tarantula = (rate_fail / denom_tarantula) if denom_tarantula > 0 else 0.0
            
            scores.append({
                "line": line,
                "ochiai": ochiai,
                "tarantula": tarantula,
                "suspiciousness": max(ochiai, tarantula)
            })
            
        # Sort by suspiciousness descending, line ascending
        return sorted(scores, key=lambda x: (-x["suspiciousness"], x["line"]))


def math_sqrt(val: float) -> float:
    return val ** 0.5
