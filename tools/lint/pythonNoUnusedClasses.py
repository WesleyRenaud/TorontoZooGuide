from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path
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
EXPORT_LIST_NAME = '__all__'


@dataclass
class ClassDefinition:
   path: Path
   line: int
   name: str


def get_display_path( path: Path ) -> str:
   return path.relative_to( ROOT ).as_posix()


def iter_production_files() -> list[ Path ]:
   return sorted(
      path
      for path in ROOT.rglob( '*.py' )
      if not EXCLUDED_PARTS & set( path.relative_to( ROOT ).parts ) )


def is_export_list( node: ast.Assign | ast.AugAssign | ast.AnnAssign ) -> bool:
   targets = node.targets if isinstance( node, ast.Assign ) else [ node.target ]

   return any(
      isinstance( target, ast.Name ) and target.id == EXPORT_LIST_NAME
      for target in targets )


class ReferenceCollector( ast.NodeVisitor ):
   references: set[ str ]
   enclosing_classes: list[ str ]


   def __init__( self, references: set[ str ] ) -> None:
      self.references = references
      self.enclosing_classes: list[ str ] = []


   def visit_ClassDef( self, node: ast.ClassDef ) -> None:
      for decorator in node.decorator_list:
         self.visit( decorator )

      for base in node.bases:
         self.visit( base )

      for keyword in node.keywords:
         self.visit( keyword )

      self.enclosing_classes.append( node.name )

      for item in node.body:
         self.visit( item )

      self.enclosing_classes.pop()


   def visit_Assign( self, node: ast.Assign ) -> None:
      if not is_export_list( node ):
         self.generic_visit( node )


   def visit_AugAssign( self, node: ast.AugAssign ) -> None:
      if not is_export_list( node ):
         self.generic_visit( node )


   def visit_AnnAssign( self, node: ast.AnnAssign ) -> None:
      if not is_export_list( node ):
         self.generic_visit( node )


   def add_reference( self, name: str ) -> None:
      if name not in self.enclosing_classes:
         self.references.add( name )


   def visit_Name( self, node: ast.Name ) -> None:
      self.add_reference( node.id )


   def visit_Attribute( self, node: ast.Attribute ) -> None:
      self.add_reference( node.attr )
      self.generic_visit( node )


   def visit_Constant( self, node: ast.Constant ) -> None:
      if isinstance( node.value, str ):
         self.add_reference( node.value )


def main() -> int:
   trees = {
      path: ast.parse( path.read_text( encoding='utf-8' ) )
      for path in iter_production_files()
   }
   classes = [
      ClassDefinition( path, node.lineno, node.name )
      for path, tree in trees.items()
      for node in ast.walk( tree )
      if isinstance( node, ast.ClassDef )
   ]
   references: set[ str ] = set()

   for tree in trees.values():
      ReferenceCollector( references ).visit( tree )

   violations = [
      f'{ get_display_path( definition.path ) }:{ definition.line }: '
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
   sys.exit( main() )
