from __future__ import annotations

import ast


class PythonDocstringConstants():
   @classmethod
   def docstring_constant_ids( cls, tree: ast.AST ) -> set[ int ]:
      constants: set[ int ] = set()

      def consider( body: list[ ast.stmt ] ) -> None:
         if not body:
            return

         statement = body[ 0 ]

         if (
               isinstance( statement, ast.Expr )
               and isinstance( statement.value, ast.Constant )
               and isinstance( statement.value.value, str ) ):
            constants.add( id( statement.value ) )

      if isinstance( tree, ast.Module ):
         consider( tree.body )

      for node in ast.walk( tree ):
         if isinstance( node, ( ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef ) ):
            consider( node.body )

      return constants
