from __future__ import annotations

import ast

from tools.lint.python_definition_start_line import PythonDefinitionStartLine


def _first_statement( source: str ) -> ast.stmt:
   return ast.parse( source ).body[ 0 ]


def Test_GetStartLine_TestUndecoratedFunction_ExpectDefinitionLine() -> None:
   assert PythonDefinitionStartLine.get_start_line(
      _first_statement( '\n\ndef a() -> None:\n   pass\n' ) ) == 3


def Test_GetStartLine_TestDecoratedFunction_ExpectFirstDecoratorLine() -> None:
   assert PythonDefinitionStartLine.get_start_line(
      _first_statement( '\n@staticmethod\n@other\ndef a() -> None:\n   pass\n' ) ) == 2


def Test_GetStartLine_TestDecoratedAsyncFunction_ExpectDecoratorLine() -> None:
   assert PythonDefinitionStartLine.get_start_line(
      _first_statement( '@deco\nasync def a() -> None:\n   pass\n' ) ) == 1


def Test_GetStartLine_TestDecoratedClass_ExpectDecoratorLine() -> None:
   assert PythonDefinitionStartLine.get_start_line(
      _first_statement( '\n@dataclass\nclass A:\n   pass\n' ) ) == 2


def Test_GetStartLine_TestAssignment_ExpectStatementLine() -> None:
   assert PythonDefinitionStartLine.get_start_line(
      _first_statement( '\nCOUNT = 1\n' ) ) == 2
