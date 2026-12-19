from __future__ import annotations

import ast


class PythonDefinedClassFieldCollector():


   @classmethod
   def assigned_name_targets( cls, target: ast.AST ) -> set[ str ]:
      if isinstance( target, ast.Name ):
         return { target.id }

      if isinstance( target, ( ast.Tuple, ast.List ) ):
         names: set[ str ] = set()

         for element in target.elts:
            names.update( cls.assigned_name_targets( element ) )

         return names

      return set()


   @classmethod
   def statement_field_names( cls, item: ast.stmt ) -> set[ str ]:
      if isinstance( item, ast.AnnAssign ) and isinstance( item.target, ast.Name ):
         return { item.target.id }

      if not isinstance( item, ast.Assign ):
         return set()

      names: set[ str ] = set()

      for target in item.targets:
         names.update( cls.assigned_name_targets( target ) )

      return names


   @classmethod
   def class_body_field_names( cls, node: ast.ClassDef ) -> set[ str ]:
      names: set[ str ] = set()

      for item in node.body:
         names.update( cls.statement_field_names( item ) )

      return names


   @classmethod
   def base_class_fields(
         cls,
         node: ast.ClassDef,
         class_map: dict[ str, ast.ClassDef ],
         seen: set[ str ] ) -> set[ str ]:
      names: set[ str ] = set()

      for base in node.bases:
         if not isinstance( base, ast.Name ) or base.id not in class_map:
            continue

         names.update( cls.defined_class_fields( class_map[ base.id ], class_map, seen ) )

      return names


   @classmethod
   def defined_class_fields(
         cls,
         node: ast.ClassDef,
         class_map: dict[ str, ast.ClassDef ],
         seen: set[ str ] ) -> set[ str ]:
      if node.name in seen:
         return set()

      seen.add( node.name )
      names = cls.class_body_field_names( node )
      names.update( cls.base_class_fields( node, class_map, seen ) )

      return names
