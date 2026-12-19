from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.shared.text_values import TextValues
from tools.lint.python_lint_paths import PythonLintPaths


class PythonClassFileNameStyle():
   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )


   @classmethod
   def snake_to_pascal( cls, stem: str ) -> str:
      return ''.join( word.capitalize() for word in stem.split( '_' ) )


   @classmethod
   def parse_module( cls, path: Path ) -> ast.Module:
      try:
         return ast.parse( path.read_text() )
      except SyntaxError as error:
         raise ValueError( AppStringProvider.format(
            'lint.messages.syntaxError',
            path=cls.get_display_path( path ),
            error=error ) ) from error


   @classmethod
   def class_names( cls, tree: ast.Module ) -> list[ str ]:
      return [
         node.name
         for node in tree.body
         if isinstance( node, ast.ClassDef )
      ]


   @classmethod
   def class_count_violation(
         cls,
         display_path: str,
         expected: str,
         classes: list[ str ] ) -> str | None:
      if len( classes ) == 0:
         return AppStringProvider.format(
            'lint.messages.oneClassNone',
            path=display_path,
            expected=expected )

      if len( classes ) > 1:
         return AppStringProvider.format(
            'lint.messages.oneClassMany',
            path=display_path,
            count=len( classes ),
            names=TextValues.join_comma( classes ) )

      return None


   @classmethod
   def class_name_violations(
         cls,
         display_path: str,
         expected: str,
         classes: list[ str ] ) -> list[ str ]:
      count_violation = cls.class_count_violation( display_path, expected, classes )

      if count_violation != None:
         return [ count_violation ]

      if classes[ 0 ] == expected:
         return []

      return [ AppStringProvider.format(
         'lint.messages.classNameMismatch',
         path=display_path,
         name=classes[ 0 ],
         expected=expected ) ]


   @classmethod
   def check_file( cls, path: Path ) -> list[ str ]:
      return cls.class_name_violations(
         cls.get_display_path( path ),
         cls.snake_to_pascal( path.stem ),
         cls.class_names( cls.parse_module( path ) ) )
