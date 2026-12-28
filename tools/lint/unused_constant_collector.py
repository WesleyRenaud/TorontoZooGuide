from __future__ import annotations

import ast
from pathlib import Path
import re

from tools.lint.constant_definition import ConstantDefinition


class UnusedConstantCollector( ast.NodeVisitor ):
   CONSTANT_NAME = re.compile( r'^_?[A-Z][A-Z0-9_]{2,}$' )
   ENUM_BASES = { 'Enum', 'IntEnum', 'StrEnum' }
   path: Path
   definitions: list[ ConstantDefinition ]
   references: set[ str ]
   enum_depth: int
   function_depth: int


   def __init__(
         self,
         path: Path,
         definitions: list[ ConstantDefinition ],
         references: set[ str ] ) -> None:
      self.path = path
      self.definitions = definitions
      self.references = references
      self.enum_depth = 0
      self.function_depth = 0


   def is_constant_name( self, name: str ) -> bool:
      return self.CONSTANT_NAME.fullmatch( name ) is not None


   def base_name( self, node: ast.expr ) -> str | None:
      if isinstance( node, ast.Name ):
         return node.id

      if isinstance( node, ast.Attribute ):
         return node.attr

      return None


   def is_enum_class( self, node: ast.ClassDef ) -> bool:
      return any(
         self.base_name( base ) in self.ENUM_BASES
         for base in node.bases )


   def record_targets( self, targets: list[ ast.expr ], line: int ) -> None:
      if self.function_depth or self.enum_depth:
         return

      for target in targets:
         if isinstance( target, ast.Name ) and self.is_constant_name( target.id ):
            self.definitions.append(
               ConstantDefinition( self.path, line, target.id ) )


   def visit_function( self, node: ast.AST ) -> None:
      self.function_depth += 1
      self.generic_visit( node )
      self.function_depth -= 1


   def visit_FunctionDef( self, node: ast.FunctionDef ) -> None:
      self.visit_function( node )


   def visit_AsyncFunctionDef( self, node: ast.AsyncFunctionDef ) -> None:
      self.visit_function( node )


   def visit_ClassDef( self, node: ast.ClassDef ) -> None:
      for decorator in node.decorator_list:
         self.visit( decorator )

      for base in node.bases:
         self.visit( base )

      for keyword in node.keywords:
         self.visit( keyword )

      is_enum = self.is_enum_class( node )

      if is_enum:
         self.enum_depth += 1

      for item in node.body:
         self.visit( item )

      if is_enum:
         self.enum_depth -= 1


   def visit_Assign( self, node: ast.Assign ) -> None:
      self.record_targets( node.targets, node.lineno )
      self.generic_visit( node )


   def visit_AnnAssign( self, node: ast.AnnAssign ) -> None:
      if node.value is not None:
         self.record_targets( [ node.target ], node.lineno )

      self.generic_visit( node )


   def visit_Name( self, node: ast.Name ) -> None:
      if isinstance( node.ctx, ast.Load ):
         self.references.add( node.id )


   def visit_Attribute( self, node: ast.Attribute ) -> None:
      if isinstance( node.ctx, ast.Load ):
         self.references.add( node.attr )

      self.generic_visit( node )


   def visit_ImportFrom( self, node: ast.ImportFrom ) -> None:
      for alias in node.names:
         if alias.name != '*':
            self.references.add( alias.name )
