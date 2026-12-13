from __future__ import annotations

import ast
from pathlib import Path
import re

from tools.lint.method_definition import MethodDefinition
from tools.lint.method_references import MethodReferences
from tools.lint.project_root import ProjectRoot
from tools.lint.unused_method_reference_collector import UnusedMethodReferenceCollector


class PythonNoUnusedMethods():
   ROOT = ProjectRoot.find()
   EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }
   DUNDER_PATTERN = re.compile( r'^__\w+__$' )
   DYNAMIC_DISPATCH_PATTERNS = {
      'BaseHTTPRequestHandler': re.compile( r'^do_[A-Z]+$' ),
      'NodeVisitor': re.compile( r'^visit_[A-Z]\w*$' ),
   }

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
   def base_names( cls, node: ast.ClassDef ) -> list[ str ]:
      names: list[ str ] = []

      for base in node.bases:
         if isinstance( base, ast.Subscript ):
            base = base.value

         if isinstance( base, ast.Name ):
            names.append( base.id )
         elif isinstance( base, ast.Attribute ):
            names.append( base.attr )

      return names


   @classmethod
   def is_dispatched_dynamically( cls, name: str, bases: list[ str ] ) -> bool:
      for base in bases:
         pattern = cls.DYNAMIC_DISPATCH_PATTERNS.get( base )

         if pattern is not None and pattern.match( name ):
            return True

      return False


   @classmethod
   def class_families( cls, classes: dict[ str, list[ str ] ] ) -> dict[ str, set[ str ] ]:
      neighbours: dict[ str, set[ str ] ] = { name: set() for name in classes }

      for name, bases in classes.items():
         for base in bases:
            if base in neighbours:
               neighbours[ name ].add( base )
               neighbours[ base ].add( name )

      families: dict[ str, set[ str ] ] = {}

      for name in classes:
         family: set[ str ] = set()
         pending = [ name ]

         while pending:
            current = pending.pop()

            if current in family:
               continue

            family.add( current )
            pending.extend( neighbours[ current ] )

         families[ name ] = family

      return families


   @classmethod
   def is_method_used(
         cls,
         method: MethodDefinition,
         references: MethodReferences,
         families: dict[ str, set[ str ] ] ) -> bool:
      if method.name in references.unqualified:
         return True

      return any(
         method.name in references.qualified.get( class_name, set() )
         for class_name in families[ method.class_name ] )


   @classmethod
   def main( cls ) -> int:
      trees = {
         path: ast.parse( path.read_text( encoding='utf-8' ) )
         for path in cls.iter_production_files()
      }
      classes: dict[ str, list[ str ] ] = {}
      methods: list[ MethodDefinition ] = []

      for path, tree in trees.items():
         for node in ast.walk( tree ):
            if not isinstance( node, ast.ClassDef ):
               continue

            bases = cls.base_names( node )
            classes[ node.name ] = bases

            for item in node.body:
               if not isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
                  continue

               if cls.DUNDER_PATTERN.match( item.name ) or cls.is_dispatched_dynamically( item.name, bases ):
                  continue

               methods.append( MethodDefinition( path, item.lineno, node.name, item.name ) )

      references = MethodReferences()

      for tree in trees.values():
         UnusedMethodReferenceCollector( set( classes ), references ).visit( tree )

      families = cls.class_families( classes )
      violations = [
         f'{ cls.get_display_path( method.path ) }:{ method.line }: '
         f'{ method.class_name }.{ method.name } is not used outside tests'
         for method in methods
         if not cls.is_method_used( method, references, families )
      ]

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( f'\nFound { len( violations ) } unused method(s). Delete them; tests should not keep production methods alive.' )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonNoUnusedMethods.main() )
