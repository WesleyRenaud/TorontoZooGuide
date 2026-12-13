from __future__ import annotations

import ast


class UnusedClassReferenceCollector( ast.NodeVisitor ):
   EXPORT_LIST_NAME = '__all__'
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


   def is_export_list( self, node: ast.Assign | ast.AugAssign | ast.AnnAssign ) -> bool:
      targets = node.targets if isinstance( node, ast.Assign ) else [ node.target ]

      return any(
         isinstance( target, ast.Name ) and target.id == self.EXPORT_LIST_NAME
         for target in targets )


   def visit_Assign( self, node: ast.Assign ) -> None:
      if not self.is_export_list( node ):
         self.generic_visit( node )


   def visit_AugAssign( self, node: ast.AugAssign ) -> None:
      if not self.is_export_list( node ):
         self.generic_visit( node )


   def visit_AnnAssign( self, node: ast.AnnAssign ) -> None:
      if not self.is_export_list( node ):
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
