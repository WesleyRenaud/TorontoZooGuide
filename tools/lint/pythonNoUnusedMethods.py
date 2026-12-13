from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path
import re
import sys


def find_root() -> Path:
   current = Path( __file__ ).resolve().parent

   while current != current.parent:
      if ( current / 'pyproject.toml' ).exists():
         return current

      current = current.parent

   return Path( __file__ ).resolve().parents[ 2 ]


ROOT = find_root()
EXCLUDED_PARTS = { '.git', '.venv', '__pycache__', 'node_modules', 'tests' }
DUNDER_PATTERN = re.compile( r'^__\w+__$' )
DYNAMIC_DISPATCH_PATTERNS = {
   'BaseHTTPRequestHandler': re.compile( r'^do_[A-Z]+$' ),
   'NodeVisitor': re.compile( r'^visit_[A-Z]\w*$' ),
}
SELF_NAMES = { 'cls', 'self' }


@dataclass
class MethodDefinition:
   path: Path
   line: int
   class_name: str
   name: str


@dataclass
class References:
   qualified: dict[ str, set[ str ] ] = field( default_factory=dict )
   unqualified: set[ str ] = field( default_factory=set )


def get_display_path( path: Path ) -> str:
   return path.relative_to( ROOT ).as_posix()


def iter_production_files() -> list[ Path ]:
   return sorted(
      path
      for path in ROOT.rglob( '*.py' )
      if not EXCLUDED_PARTS & set( path.relative_to( ROOT ).parts ) )


def base_names( node: ast.ClassDef ) -> list[ str ]:
   names: list[ str ] = []

   for base in node.bases:
      if isinstance( base, ast.Subscript ):
         base = base.value

      if isinstance( base, ast.Name ):
         names.append( base.id )
      elif isinstance( base, ast.Attribute ):
         names.append( base.attr )

   return names


def is_dispatched_dynamically( name: str, bases: list[ str ] ) -> bool:
   for base in bases:
      pattern = DYNAMIC_DISPATCH_PATTERNS.get( base )

      if pattern is not None and pattern.match( name ):
         return True

   return False


class ReferenceCollector( ast.NodeVisitor ):
   class_names: set[ str ]
   references: References
   enclosing_classes: list[ str ]
   enclosing_methods: list[ str ]


   def __init__( self, class_names: set[ str ], references: References ) -> None:
      self.class_names = class_names
      self.references = references
      self.enclosing_classes: list[ str ] = []
      self.enclosing_methods: list[ str ] = []


   def visit_ClassDef( self, node: ast.ClassDef ) -> None:
      self.enclosing_classes.append( node.name )
      self.generic_visit( node )
      self.enclosing_classes.pop()


   def visit_FunctionDef( self, node: ast.FunctionDef ) -> None:
      self.enclosing_methods.append( node.name )
      self.generic_visit( node )
      self.enclosing_methods.pop()


   def visit_AsyncFunctionDef( self, node: ast.AsyncFunctionDef ) -> None:
      self.enclosing_methods.append( node.name )
      self.generic_visit( node )
      self.enclosing_methods.pop()


   def is_recursive_call( self, owner: ast.expr, name: str ) -> bool:
      if not self.enclosing_methods or self.enclosing_methods[ -1 ] != name:
         return False

      if not isinstance( owner, ast.Name ):
         return False

      return owner.id in SELF_NAMES or owner.id in self.enclosing_classes[ -1: ]


   def visit_Attribute( self, node: ast.Attribute ) -> None:
      owner = node.value

      if not self.is_recursive_call( owner, node.attr ):
         if isinstance( owner, ast.Name ) and owner.id in self.class_names:
            self.references.qualified.setdefault( owner.id, set() ).add( node.attr )
         else:
            self.references.unqualified.add( node.attr )

      self.generic_visit( node )


   def visit_Name( self, node: ast.Name ) -> None:
      if not self.enclosing_methods:
         self.references.unqualified.add( node.id )


   def visit_Constant( self, node: ast.Constant ) -> None:
      if isinstance( node.value, str ):
         self.references.unqualified.add( node.value )


def class_families( classes: dict[ str, list[ str ] ] ) -> dict[ str, set[ str ] ]:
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


def is_method_used(
      method: MethodDefinition,
      references: References,
      families: dict[ str, set[ str ] ] ) -> bool:
   if method.name in references.unqualified:
      return True

   return any(
      method.name in references.qualified.get( class_name, set() )
      for class_name in families[ method.class_name ] )


def main() -> int:
   trees = {
      path: ast.parse( path.read_text( encoding='utf-8' ) )
      for path in iter_production_files()
   }
   classes: dict[ str, list[ str ] ] = {}
   methods: list[ MethodDefinition ] = []

   for path, tree in trees.items():
      for node in ast.walk( tree ):
         if not isinstance( node, ast.ClassDef ):
            continue

         bases = base_names( node )
         classes[ node.name ] = bases

         for item in node.body:
            if not isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
               continue

            if DUNDER_PATTERN.match( item.name ) or is_dispatched_dynamically( item.name, bases ):
               continue

            methods.append( MethodDefinition( path, item.lineno, node.name, item.name ) )

   references = References()

   for tree in trees.values():
      ReferenceCollector( set( classes ), references ).visit( tree )

   families = class_families( classes )
   violations = [
      f'{ get_display_path( method.path ) }:{ method.line }: '
      f'{ method.class_name }.{ method.name } is not used outside tests'
      for method in methods
      if not is_method_used( method, references, families )
   ]

   if not violations:
      return 0

   for violation in violations:
      print( violation )

   print( f'\nFound { len( violations ) } unused method(s). Delete them; tests should not keep production methods alive.' )
   return 1


if __name__ == '__main__':
   sys.exit( main() )
