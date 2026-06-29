"""AST-based Semantic-Preserving Mutation (SPM) Engine for Python.

This module provides classes and functions to perform semantic-preserving transformations
on Python abstract syntax trees (ASTs). Specifically, it implements:
1. IdentifierMutator: Renames local variables/arguments to abstract names.
2. StructuralMutator: Injects dead code (dummy assignments, dead conditionals).
"""

import ast
import argparse
import sys
from typing import Set, Dict, Optional, List, Union


class Scope:
    """Represents a lexical scope in Python code to track variable bindings."""

    def __init__(self, parent: Optional["Scope"] = None, is_function: bool = False, is_class: bool = False) -> None:
        self.parent: Optional[Scope] = parent
        self.is_function: bool = is_function
        self.is_class: bool = is_class
        self.bound_names: Set[str] = set()
        self.globals: Set[str] = set()
        self.nonlocals: Set[str] = set()
        self.renames: Dict[str, str] = {}

    def lookup(self, name: str) -> Optional[str]:
        """Look up a name in the scope hierarchy, returning its renamed target if found.

        If the scope is a class scope, we skip name lookup within it and delegate to the parent
        because class attributes are not accessed as local variables inside method scopes.
        """
        if self.is_class:
            if self.parent:
                return self.parent.lookup(name)
            return None

        if name in self.bound_names:
            return self.renames.get(name)

        if self.parent:
            return self.parent.lookup(name)

        return None


class ScopeBuilder(ast.NodeVisitor):
    """AST visitor to build the lexical scope tree and map local variables to abstract renames."""

    def __init__(self) -> None:
        self.current_scope: Scope = Scope()  # Module/Global scope

    def visit_Module(self, node: ast.Module) -> None:
        node.scope = self.current_scope  # type: ignore[attr-defined]
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.visit_function(node)

    def visit_Lambda(self, node: ast.Lambda) -> None:
        self.visit_function(node, is_lambda=True)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        # The class name itself is bound in the current scope
        self.current_scope.bound_names.add(node.name)

        # Create class scope
        parent_scope = self.current_scope
        class_scope = Scope(parent=parent_scope, is_class=True)
        node.scope = class_scope  # type: ignore[attr-defined]

        self.current_scope = class_scope
        self.generic_visit(node)
        self.current_scope = parent_scope

    def visit_function(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda], is_lambda: bool = False) -> None:
        if not is_lambda:
            # The function name itself is bound in the outer scope
            self.current_scope.bound_names.add(node.name)  # type: ignore[union-attr]

        # Create function scope
        parent_scope = self.current_scope
        func_scope = Scope(parent=parent_scope, is_function=True)
        node.scope = func_scope  # type: ignore[attr-defined]

        # Collect function/lambda arguments
        args = node.args
        for arg in args.posonlyargs + args.args + args.kwonlyargs:
            func_scope.bound_names.add(arg.arg)
        if args.vararg:
            func_scope.bound_names.add(args.vararg.arg)
        if args.kwarg:
            func_scope.bound_names.add(args.kwarg.arg)

        # Collect local variable bindings within this function body
        if not is_lambda:
            self.collect_bindings_in_body(node.body, func_scope)  # type: ignore[union-attr]

        # Generate deterministic abstract renames sorted by variable name
        for idx, name in enumerate(sorted(func_scope.bound_names)):
            func_scope.renames[name] = f"var_{idx}"

        # Recurse under this function scope
        self.current_scope = func_scope
        self.generic_visit(node)
        self.current_scope = parent_scope

    def collect_bindings_in_body(self, body_nodes: List[ast.stmt], scope: Scope) -> None:
        """Collect all variable definitions and assignments inside a function body.

        Does not enter nested functions, classes, or lambdas to isolate local scope bindings.
        """
        class LocalBinder(ast.NodeVisitor):
            def __init__(self) -> None:
                self.bound: Set[str] = set()
                self.globals: Set[str] = set()
                self.nonlocals: Set[str] = set()

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                self.bound.add(node.name)

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
                self.bound.add(node.name)

            def visit_ClassDef(self, node: ast.ClassDef) -> None:
                self.bound.add(node.name)

            def visit_Lambda(self, node: ast.Lambda) -> None:
                pass  # Lambdas inside functions don't bind names in the function body scope

            def visit_Global(self, node: ast.Global) -> None:
                self.globals.update(node.names)

            def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
                self.nonlocals.update(node.names)

            def visit_Name(self, node: ast.Name) -> None:
                if isinstance(node.ctx, ast.Store):
                    self.bound.add(node.id)

            def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
                if node.name:
                    self.bound.add(node.name)
                self.generic_visit(node)

            def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
                if isinstance(node.target, ast.Name):
                    self.bound.add(node.target.id)
                self.generic_visit(node)

        binder = LocalBinder()
        for stmt in body_nodes:
            binder.visit(stmt)

        scope.globals.update(binder.globals)
        scope.nonlocals.update(binder.nonlocals)

        actual_bounds = binder.bound - (scope.globals | scope.nonlocals)
        scope.bound_names.update(actual_bounds)


class IdentifierMutator(ast.NodeTransformer):
    """AST transformer that renames local variable identifiers to abstract names."""

    def __init__(self) -> None:
        self.current_scope: Optional[Scope] = None

    def visit_Module(self, node: ast.Module) -> ast.Module:
        self.current_scope = getattr(node, "scope", None)
        self.generic_visit(node)
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        outer_scope = self.current_scope
        if outer_scope:
            new_name = outer_scope.lookup(node.name)
            if new_name:
                node.name = new_name

        self.current_scope = getattr(node, "scope", None)
        self.generic_visit(node)
        self.current_scope = outer_scope
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        outer_scope = self.current_scope
        if outer_scope:
            new_name = outer_scope.lookup(node.name)
            if new_name:
                node.name = new_name

        self.current_scope = getattr(node, "scope", None)
        self.generic_visit(node)
        self.current_scope = outer_scope
        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.ClassDef:
        outer_scope = self.current_scope
        if outer_scope:
            new_name = outer_scope.lookup(node.name)
            if new_name:
                node.name = new_name

        self.current_scope = getattr(node, "scope", None)
        self.generic_visit(node)
        self.current_scope = outer_scope
        return node

    def visit_Lambda(self, node: ast.Lambda) -> ast.Lambda:
        outer_scope = self.current_scope
        self.current_scope = getattr(node, "scope", None)
        self.generic_visit(node)
        self.current_scope = outer_scope
        return node

    def visit_Name(self, node: ast.Name) -> ast.Name:
        if self.current_scope:
            new_name = self.current_scope.lookup(node.id)
            if new_name:
                node.id = new_name
        return node

    def visit_arg(self, node: ast.arg) -> ast.arg:
        if self.current_scope:
            new_name = self.current_scope.lookup(node.arg)
            if new_name:
                node.arg = new_name
        return node

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.ExceptHandler:
        if node.name and self.current_scope:
            new_name = self.current_scope.lookup(node.name)
            if new_name:
                node.name = new_name
        self.generic_visit(node)
        return node

    def visit_Nonlocal(self, node: ast.Nonlocal) -> ast.Nonlocal:
        if self.current_scope:
            new_names = []
            for name in node.names:
                new_name = self.current_scope.lookup(name)
                new_names.append(new_name if new_name else name)
            node.names = new_names
        return node


class StructuralMutator(ast.NodeTransformer):
    """AST transformer that injects unreachable/dummy structural dead code into functions."""

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        self.generic_visit(node)
        self.mutate_body(node)
        return node

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AsyncFunctionDef:
        self.generic_visit(node)
        self.mutate_body(node)
        return node

    def mutate_body(self, node: Union[ast.FunctionDef, ast.AsyncFunctionDef]) -> None:
        """Injects non-state-altering dead-code statements into the function body."""
        # 1. _dummy = 0
        dummy_assign = ast.Assign(
            targets=[ast.Name(id="_dummy", ctx=ast.Store())],
            value=ast.Constant(value=0)
        )
        ast.copy_location(dummy_assign, node)

        # 2. if False: pass
        if_false = ast.If(
            test=ast.Constant(value=False),
            body=[ast.Pass()],
            orelse=[]
        )
        ast.copy_location(if_false, node)

        # Determine insertion index: skip docstring if it exists at index 0
        idx = 0
        if node.body and self.is_docstring(node.body[0]):
            idx = 1

        node.body.insert(idx, dummy_assign)
        node.body.insert(idx + 1, if_false)

    def is_docstring(self, node: ast.AST) -> bool:
        """Checks if a statement node represents a docstring."""
        if isinstance(node, ast.Expr):
            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                return True
        return False


def mutate_code(source_code: str, rename_identifiers: bool = True, inject_structure: bool = True) -> str:
    """Applies mutations to the source code and returns the mutated output."""
    tree = ast.parse(source_code)

    if rename_identifiers:
        # Pass 1: Build the scope tree
        builder = ScopeBuilder()
        builder.visit(tree)
        # Pass 2: Rename local variable identifiers
        renamer = IdentifierMutator()
        tree = renamer.visit(tree)

    if inject_structure:
        # Pass 3: Inject structural dead code
        structural = StructuralMutator()
        tree = structural.visit(tree)

    # Clean missing locations to ensure compiler-safety
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)


def main() -> None:
    parser = argparse.ArgumentParser(description="AST-based Semantic-Preserving Mutator (SPM) Engine.")
    parser.add_argument("file", nargs="?", help="Python file to mutate (reads from stdin if omitted).")
    parser.add_argument("--no-rename", action="store_true", help="Disable identifier renaming.")
    parser.add_argument("--no-structure", action="store_true", help="Disable structural dead code injection.")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            source = f.read()
    else:
        source = sys.stdin.read()

    try:
        mutated = mutate_code(
            source,
            rename_identifiers=not args.no_rename,
            inject_structure=not args.no_structure
        )
        print(mutated)
    except Exception as e:
        sys.stderr.write(f"Mutation Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
