from __future__ import annotations

import ast

from tools.lint.method_references import MethodReferences


class UnusedMethodReferenceCollector( ast.NodeVisitor ):
   SELF_NAMES = { 'cls', 'self' }
   class_names: set[ str ]
   references: MethodReferences
   enclosing_classes: list[ str ]
   enclosing_methods: list[ str ]


   def __init__( self, class_names: set[ str ], references: MethodReferences ) -> None:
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

      return owner.id in self.SELF_NAMES or owner.id in self.enclosing_classes[ -1: ]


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
