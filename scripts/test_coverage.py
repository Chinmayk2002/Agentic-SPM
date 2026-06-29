"""Utility to verify the SBFL coverage engine on generated bug samples."""

import os
from src.environments.coverage_tracker import CoverageTracker, SBFLEngine

SAMPLES_DIR = "data/baseline_samples"


def test_sbfl() -> None:
    engine = SBFLEngine()
    
    for bug_id in [1, 2, 3]:
        code_path = os.path.abspath(os.path.join(SAMPLES_DIR, f"code_{bug_id}.py"))
        test_path = os.path.abspath(os.path.join(SAMPLES_DIR, f"test_{bug_id}.py"))
        
        # Read total lines in target code
        with open(code_path, "r", encoding="utf-8") as f:
            total_lines = len(f.readlines())
            
        tracker = CoverageTracker(code_path)
        runs = tracker.execute_and_collect_runs(test_path)
        
        print(f"\nBug {bug_id} Test Runs:")
        for r in runs:
            print(f"  - Test: {r['test_name']}, Passed: {r['passed']}, Covered Lines: {sorted(r['covered_lines'])}")
            
        scores = engine.compute_coefficients(total_lines, runs)
        print(f"Bug {bug_id} Statement Suspiciousness Ranks:")
        for rank, item in enumerate(scores[:3], 1):
            print(f"  Rank {rank}: Line {item['line']} (Ochiai: {item['ochiai']:.2f}, Tarantula: {item['tarantula']:.2f})")


if __name__ == "__main__":
    test_sbfl()
