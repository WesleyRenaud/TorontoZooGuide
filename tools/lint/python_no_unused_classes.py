from __future__ import annotations

import ast
from pathlib import Path

from tools.lint.class_definition import ClassDefinition
from tools.lint.project_root import ProjectRoot
from tools.lint.unused_class_reference_collector import UnusedClassReferenceCollector


class PythonNoUnusedClasses():
   ROOT = ProjectRoot.find()
   EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return path.relative_to( cls.ROOT ).as_posix()


   @classmethod
   def iter_production_files( cls ) -> list[ Path ]:
      return sorted(
         path
         for path in cls.ROOT.rglob( '*.py' )
         if not cls.EXCLUDED_PARTS & set( path.relative_to( cls.ROOT ).parts ) )


   @classmethod
   def main( cls ) -> int:
      trees = {
         path: ast.parse( path.read_text( encoding='utf-8' ) )
         for path in cls.iter_production_files()
      }
      classes = [
         ClassDefinition( path, node.lineno, node.name )
         for path, tree in trees.items()
         for node in ast.walk( tree )
         if isinstance( node, ast.ClassDef )
      ]
      references: set[ str ] = set()

      for tree in trees.values():
         UnusedClassReferenceCollector( references ).visit( tree )

      violations = [
         f'{ cls.get_display_path( definition.path ) }:{ definition.line }: '
         f'{ definition.name } is not used outside tests'
         for definition in classes
         if definition.name not in references
      ]

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( f'\nFound { len( violations ) } unused class(es). Delete them; tests should not keep production classes alive.' )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonNoUnusedClasses.main() )
