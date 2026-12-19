from __future__ import annotations

import ast

from tools.lint.python_docstring_constants import PythonDocstringConstants
from tools.lint.python_fixture_literal_kind import PythonFixtureLiteralKind


class PythonFixtureLiteralCollector():
   @classmethod
   def fixture_literals( cls, tree: ast.AST ) -> list[ ast.Constant ]:
      skipped = PythonDocstringConstants.docstring_constant_ids( tree )
      literals: list[ ast.Constant ] = []

      def visit( node: ast.AST, in_joined_string: bool ) -> None:
         if isinstance( node, ast.JoinedStr ):
            in_joined_string = True

         if (
               not in_joined_string
               and isinstance( node, ast.Constant )
               and isinstance( node.value, str )
               and id( node ) not in skipped
               and PythonFixtureLiteralKind.fixture_literal_kind( node.value ) is not None ):
            literals.append( node )

         for child in ast.iter_child_nodes( node ):
            visit( child, in_joined_string )

      visit( tree, False )
      literals.sort( key=lambda node: ( node.lineno, node.col_offset ) )
      return literals


   @classmethod
   def group_fixture_literals( cls, tree: ast.AST ) -> dict[ str, list[ ast.Constant ] ]:
      grouped: dict[ str, list[ ast.Constant ] ] = {}

      for node in cls.fixture_literals( tree ):
         grouped.setdefault( node.value, [] ).append( node )

      return grouped
