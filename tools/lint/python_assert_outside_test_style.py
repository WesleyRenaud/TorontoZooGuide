from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonAssertOutsideTestStyle():
   TEST_NAME_PREFIXES = ( 'Test_', 'test_' )


   @classmethod
   def is_test_definition( cls, node: ast.AST ) -> bool:
      if not isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
         return False

      return node.name.startswith( cls.TEST_NAME_PREFIXES )


   @classmethod
   def add_asserts_outside_tests(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         node: ast.AST,
         inside_test: bool ) -> None:
      if isinstance( node, ast.Assert ) and not inside_test:
         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno,
            node.col_offset + 1,
            AppStringProvider.format( 'lint.messages.assertOutsideTest' ) )

      for child in ast.iter_child_nodes( node ):
         child_inside_test = inside_test

         if isinstance( child, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda ) ):
            child_inside_test = cls.is_test_definition( child )

         cls.add_asserts_outside_tests(
            violations,
            path,
            child,
            child_inside_test )


   @classmethod
   def check_file(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      violations: list[ HouseStyleViolation ] = []
      cls.add_asserts_outside_tests( violations, path, tree, False )

      return violations
