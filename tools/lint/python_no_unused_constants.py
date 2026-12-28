from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.constant_definition import ConstantDefinition
from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.unused_constant_collector import UnusedConstantCollector


class PythonNoUnusedConstants():
   ROOT = ProjectRoot.find()
   EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def iter_production_files( cls ) -> list[ Path ]:
      return sorted(
         path
         for path in cls.ROOT.rglob( '*.py' )
         if not cls.EXCLUDED_PARTS & set( path.relative_to( cls.ROOT ).parts ) )


   @classmethod
   def unused_constant_message( cls, definition: ConstantDefinition ) -> str:
      return AppStringProvider.format(
         'lint.messages.unusedClass',
         path=cls.get_display_path( definition.path ),
         line=definition.line,
         name=definition.name )


   @classmethod
   def collect_violations( cls ) -> list[ str ]:
      definitions: list[ ConstantDefinition ] = []
      references: set[ str ] = set()

      for path in cls.iter_production_files():
         UnusedConstantCollector( path, definitions, references ).visit(
            ast.parse( path.read_text( encoding='utf-8' ) ) )

      return [
         cls.unused_constant_message( definition )
         for definition in definitions
         if definition.name not in references
      ]


   @classmethod
   def report_violations( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundUnusedConstants',
         count=len( violations ) ) )
      return 1


   @classmethod
   def main( cls ) -> int:
      return cls.report_violations( cls.collect_violations() )


if __name__ == '__main__':
   raise SystemExit( PythonNoUnusedConstants.main() )
