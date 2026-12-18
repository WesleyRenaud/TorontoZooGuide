from __future__ import annotations

import ast
from fnmatch import fnmatch
from pathlib import Path
import tomllib
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.project_root import ProjectRoot
from tools.lint.python_bracket_spacing_style import PythonBracketSpacingStyle
from tools.lint.python_class_field_style import PythonClassFieldStyle
from tools.lint.python_method_spacing_style import PythonMethodSpacingStyle
from tools.lint.python_type_annotation_style import PythonTypeAnnotationStyle


class PythonHouseStyle():
   ROOT = ProjectRoot.find()


   @classmethod
   def load_style_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_style', {} )
      )


   @classmethod
   def is_excluded_path( cls, path: Path, excluded_patterns: list[ str ] ) -> bool:
      relative_path = path.relative_to( cls.ROOT ).as_posix()

      if any( part in { '.git', '__pycache__', 'node_modules' } for part in path.parts ):
         return True

      for pattern in excluded_patterns:
         if fnmatch( relative_path, pattern ):
            return True

      return False


   @classmethod
   def parse_tree( cls, file_text: str ) -> ast.AST | None:
      try:
         return ast.parse( file_text )
      except SyntaxError:
         return None


   @classmethod
   def check_tree(
         cls,
         path: Path,
         file_text: str,
         tree: ast.AST,
         blank_lines_between_methods: int,
         enforce_typing: bool ) -> list[ HouseStyleViolation ]:
      violations: list[ HouseStyleViolation ] = []

      violations.extend( PythonMethodSpacingStyle.check_file(
         path,
         file_text,
         tree,
         blank_lines_between_methods ) )
      violations.extend( PythonClassFieldStyle.check_file( path, tree ) )

      if enforce_typing:
         violations.extend( PythonTypeAnnotationStyle.check_file( path, tree ) )

      return violations


   @classmethod
   def check_file(
         cls,
         path: Path,
         blank_lines_between_methods: int,
         enforce_typing: bool ) -> list[ HouseStyleViolation ]:
      file_text = path.read_text()
      tree = cls.parse_tree( file_text )
      violations: list[ HouseStyleViolation ] = []

      if tree is not None:
         violations.extend( cls.check_tree(
            path,
            file_text,
            tree,
            blank_lines_between_methods,
            enforce_typing ) )

      violations.extend( PythonBracketSpacingStyle.check_file( path, file_text ) )

      return violations


   @classmethod
   def main( cls ) -> int:
      style_config = cls.load_style_config()
      excluded_patterns = style_config.get( 'exclude', [] )
      blank_lines_between_methods = style_config.get( 'blank_lines_between_methods', 2 )
      enforce_typing = style_config.get( 'enforce_typing', True )
      violations: list[ HouseStyleViolation ] = []

      for path in sorted( cls.ROOT.rglob( '*.py' ) ):
         if cls.is_excluded_path( path, excluded_patterns ):
            continue

         violations.extend(
            cls.check_file(
               path,
               blank_lines_between_methods,
               enforce_typing ) )

      if not violations:
         return 0

      for path, line, column, message in violations:
         print( AppStringProvider.format(
            'lint.messages.location',
            path=path,
            line=line,
            column=column,
            message=message ) )

      print( AppStringProvider.format(
         'lint.messages.foundHouseStyleViolations',
         count=len( violations ) ) )

      return 1


if __name__ == '__main__':
   raise SystemExit( PythonHouseStyle.main() )
