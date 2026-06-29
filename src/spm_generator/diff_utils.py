"""Diffing and AST subtree extraction utilities.

Enables optimized context transmissions by extracting unified diffs and localized
AST sub-trees of mutated regions, preventing context window bloat and model distraction.
"""

import ast
import difflib
from typing import Optional


def get_unified_diff(original: str, mutated: str, file_name: str) -> str:
    """Computes a clean unified diff string between the original and mutated code."""
    orig_lines = original.splitlines(keepends=True)
    mut_lines = mutated.splitlines(keepends=True)
    
    diff = difflib.unified_diff(
        orig_lines,
        mut_lines,
        fromfile=f"a/{file_name}",
        tofile=f"b/{file_name}"
    )
    return "".join(diff)


class SubtreeFinder(ast.NodeVisitor):
    """AST visitor to find the node enclosing a target line range."""

    def __init__(self, start_line: int, end_line: int) -> None:
        self.start = start_line
        self.end = end_line
        self.enclosing_node: Optional[ast.AST] = None

    def generic_visit(self, node: ast.AST) -> None:
        if hasattr(node, "lineno"):
            # Check if this node encloses the line range
            # Note: ast.AST nodes in newer Pythons have end_lineno
            end_lineno = getattr(node, "end_lineno", node.lineno)
            if node.lineno <= self.start and end_lineno >= self.end:
                # We want the deepest nested node that encloses the lines
                # So we update our enclosing node and recurse deeper
                self.enclosing_node = node
        
        super().generic_visit(node)


def get_local_ast_subtree(code: str, start_line: int, end_line: int) -> str:
    """Extracts the smallest enclosing AST block (e.g. function body) around line ranges.

    If parsing or extraction fails, defaults to the raw lines of the range.
    """
    try:
        tree = ast.parse(code)
        finder = SubtreeFinder(start_line, end_line)
        finder.visit(tree)
        
        if finder.enclosing_node:
            # unparse the enclosing AST node (e.g., the function definition)
            return ast.unparse(finder.enclosing_node)
    except Exception:
        pass

    # Fallback to simple line slicing
    lines = code.splitlines()
    sub_lines = lines[max(0, start_line - 5):min(len(lines), end_line + 5)]
    return "\n".join(sub_lines)
