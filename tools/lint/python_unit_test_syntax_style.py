from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonUnitTestSyntaxStyle():
   TEST_NAME_PREFIX = 'Test_'


   @classmethod
   def check_test_syntax(
         cls,
         test_path: Path,
         tree: ast.AST,
         *,
         check_nested_definitions: bool ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      violations = [
         AppStringProvider.format(
            'lint.messages.noTryBlocks',
            path=display_path,
            line=node.lineno )
         for node in ast.walk( tree )
         if isinstance( node, ( ast.Try, ast.TryStar ) )
      ]

      if not check_nested_definitions:
         return violations

      def visit( node: ast.AST, test_name: str ) -> None:
         for child in ast.iter_child_nodes( node ):
            if isinstance( child, ast.ClassDef ):
               violations.append( AppStringProvider.format(
                  'lint.messages.noNestedClass',
                  path=display_path,
                  line=child.lineno,
                  name=child.name,
                  testName=test_name ) )

               for member in child.body:
                  if isinstance( member, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
                     violations.append( AppStringProvider.format(
                        'lint.messages.noNestedMethod',
                        path=display_path,
                        line=member.lineno,
                        name=member.name,
                        testName=test_name ) )

            visit( child, test_name )

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( cls.TEST_NAME_PREFIX ):
            visit( node, node.name )

      return violations
