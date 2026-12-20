from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_module_import_preamble import PythonModuleImportPreamble


class PythonInlineImportStyle():
   @classmethod
   def find_inline_import_violations(
         cls,
         path: Path,
         tree: ast.Module ) -> list[ str ]:
      allowed = {
         id( node )
         for node in PythonModuleImportPreamble.get_allowed_import_nodes( tree )
      }
      violations: list[ str ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ( ast.Import, ast.ImportFrom ) ):
            continue

         if id( node ) in allowed:
            continue

         display_path = PythonLintPaths.get_display_path( path, PythonLintPaths.ROOT )
         violations.append( AppStringProvider.format(
            'lint.messages.inlineImport',
            path=display_path,
            line=node.lineno ) )

      return violations
