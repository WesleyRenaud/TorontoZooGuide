from __future__ import annotations

import ast
from pathlib import Path
import sys
from typing import Any

from api.app_string_provider import AppStringProvider
from api.shared.text_values import TextValues
from tools.lint.project_root import ProjectRoot
from tools.lint.python_import_order_style import PythonImportOrderStyle
from tools.lint.python_inline_import_hoister import PythonInlineImportHoister
from tools.lint.python_inline_import_style import PythonInlineImportStyle
from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_module_import_preamble import PythonModuleImportPreamble


class PythonImportStyle():
   ROOT = ProjectRoot.find()
   SHOULD_FIX = '--fix' in sys.argv


   @classmethod
   def load_style_config( cls ) -> dict[ str, Any ]:
      return PythonLintConfig.load_section( cls.ROOT, 'tzg_python_style' )


   @classmethod
   def check_file( cls, path: Path ) -> list[ str ]:
      file_text = path.read_text()

      try:
         tree = ast.parse( file_text )
      except SyntaxError:
         return []

      if cls.SHOULD_FIX:
         if PythonInlineImportHoister.hoist_inline_imports( path ):
            file_text = path.read_text()
            tree = ast.parse( file_text )

      violations = PythonInlineImportStyle.find_inline_import_violations( path, tree )

      if violations and not cls.SHOULD_FIX:
         return violations

      import_nodes = PythonModuleImportPreamble.get_allowed_import_nodes( tree )

      if not import_nodes:
         return violations

      start_line, end_line = PythonImportOrderStyle.get_import_block_line_range( import_nodes )
      lines = file_text.splitlines()
      current_block = TextValues.join_lines( lines[ start_line - 1:end_line ] ).strip()
      expected_block = PythonImportOrderStyle.build_expected_import_block( import_nodes )

      if current_block != expected_block:
         if cls.SHOULD_FIX:
            updated_lines = [
               *lines[ :start_line - 1 ],
               *expected_block.splitlines(),
               *lines[ end_line: ],
            ]
            path.write_text(
               TextValues.join_lines( updated_lines )
               + ( '\n' if file_text.endswith( '\n' ) else '' ) )
         else:
            violations.append(
               AppStringProvider.format(
                  'lint.messages.unsortedImports',
                  path=PythonLintPaths.get_display_path( path, cls.ROOT ) ) )

      return violations


   @classmethod
   def main( cls ) -> int:
      style_config = cls.load_style_config()
      excluded_patterns = style_config.get( 'exclude', [] )
      violations: list[ str ] = []

      for path in sorted( cls.ROOT.rglob( '*.py' ) ):
         if PythonLintPaths.is_excluded_path( path, excluded_patterns, cls.ROOT ):
            continue

         violations.extend( cls.check_file( path ) )

      if not violations:
         return 0

      if not cls.SHOULD_FIX:
         print( AppStringProvider.format( 'lint.messages.pythonImportHeader' ) )

         for violation in violations:
            print( violation )

         print( AppStringProvider.format( 'lint.messages.pythonImportFix' ) )
         return 1

      return 0


if __name__ == '__main__':
   raise SystemExit( PythonImportStyle.main() )
