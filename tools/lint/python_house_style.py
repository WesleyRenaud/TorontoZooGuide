from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.project_root import ProjectRoot
from tools.lint.python_assert_outside_test_style import PythonAssertOutsideTestStyle
from tools.lint.python_bracket_spacing_style import PythonBracketSpacingStyle
from tools.lint.python_class_field_style import PythonClassFieldStyle
from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_method_spacing_style import PythonMethodSpacingStyle
from tools.lint.python_multiline_string_indent_style import PythonMultilineStringIndentStyle
from tools.lint.python_type_annotation_style import PythonTypeAnnotationStyle


class PythonHouseStyle():
   ROOT = ProjectRoot.find()


   @classmethod
   def load_style_config( cls ) -> dict[ str, Any ]:
      return PythonLintConfig.load_section( cls.ROOT, 'tzg_python_style' )


   @classmethod
   def is_excluded_path( cls, path: Path, excluded_patterns: list[ str ] ) -> bool:
      return PythonLintPaths.is_excluded_path( path, excluded_patterns, cls.ROOT )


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

      if tree is not None:
         violations.extend( PythonAssertOutsideTestStyle.check_file( path, tree ) )
         violations.extend( PythonMultilineStringIndentStyle.check_file( path, file_text ) )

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
