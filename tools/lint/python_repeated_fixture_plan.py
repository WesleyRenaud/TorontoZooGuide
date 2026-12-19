from __future__ import annotations

import ast

from tools.lint.fixture_literal_plan import FixtureLiteralPlan
from tools.lint.python_fixture_constant_name import PythonFixtureConstantName
from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector
from tools.lint.python_fixture_literal_kind import PythonFixtureLiteralKind


class PythonRepeatedFixturePlan():
   @classmethod
   def repeated_fixture_plan(
         cls,
         tree: ast.Module,
      ) -> dict[ str, FixtureLiteralPlan ]:
      grouped = PythonFixtureLiteralCollector.group_fixture_literals( tree )
      assignments = PythonFixtureConstantName.simple_string_assignments( tree )
      taken = PythonFixtureConstantName.bound_names( tree )
      plan: dict[ str, FixtureLiteralPlan ] = {}

      for value, nodes in grouped.items():
         if len( nodes ) < 2:
            continue

         keeper = next(
            (
               statement
               for statement in assignments
               if isinstance( statement.value, ast.Constant )
               and statement.value.value == value
            ),
            None )

         if keeper is not None and isinstance( keeper.value, ast.Constant ):
            plan[ value ] = FixtureLiteralPlan(
               PythonFixtureConstantName.assignment_name( keeper ),
               keeper,
               keeper.value )
            continue

         kind = PythonFixtureLiteralKind.fixture_literal_kind( value ) or 'phrase'
         plan[ value ] = FixtureLiteralPlan(
            PythonFixtureConstantName.constant_name( kind, value, taken ),
            None,
            None )

      return plan


   @classmethod
   def first_definition_line( cls, tree: ast.Module ) -> int | None:
      lines = [
         statement.lineno
         for statement in tree.body
         if isinstance( statement, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef ) )
      ]

      if not lines:
         return None

      return min( lines )


   @classmethod
   def executes_at_import( cls, node: ast.AST, tree: ast.Module ) -> bool:
      for statement in tree.body:
         if not isinstance( statement, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
            continue

         end_line = statement.end_lineno or statement.lineno

         if statement.lineno <= node.lineno <= end_line:
            return False

      return True


   @classmethod
   def keeper_must_move(
         cls,
         keeper: ast.Assign | ast.AnnAssign,
         nodes: list[ ast.Constant ],
         tree: ast.Module ) -> bool:
      first_definition = cls.first_definition_line( tree )

      if first_definition is not None and keeper.lineno >= first_definition:
         return True

      return any(
         node is not keeper.value
         and node.lineno < keeper.lineno
         and cls.executes_at_import( node, tree )
         for node in nodes
      )
