from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonClassFieldStyle():


   @classmethod
   def check_module_level_class_assignments(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      class_names = {
         node.name
         for node in tree.body
         if isinstance( node, ast.ClassDef )
      }
      violations: list[ HouseStyleViolation ] = []

      for node in tree.body:
         targets = node.targets if isinstance( node, ast.Assign ) else []

         if isinstance( node, ast.AnnAssign ):
            targets = [ node.target ]

         for target in targets:
            if not isinstance( target, ast.Attribute ) or not isinstance( target.value, ast.Name ):
               continue

            if target.value.id not in class_names:
               continue

            HouseStyleViolationReporter.add_violation(
               violations,
               path,
               node.lineno,
               node.col_offset + 1,
               AppStringProvider.format(
                  'lint.messages.assignOutsideMethod',
                  owner=target.value.id,
                  name=target.attr )
            )

      return violations


   @classmethod
   def class_body_field_names( cls, node: ast.ClassDef ) -> set[ str ]:
      names: set[ str ] = set()

      for item in node.body:
         if isinstance( item, ast.AnnAssign ) and isinstance( item.target, ast.Name ):
            names.add( item.target.id )
            continue

         if not isinstance( item, ast.Assign ):
            continue

         for target in item.targets:
            names.update( cls.assigned_name_targets( target ) )

      return names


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
   def defined_class_fields(
         cls,
         node: ast.ClassDef,
         class_map: dict[ str, ast.ClassDef ],
         seen: set[ str ] ) -> set[ str ]:
      if node.name in seen:
         return set()

      seen.add( node.name )
      names = cls.class_body_field_names( node )

      for base in node.bases:
         if not isinstance( base, ast.Name ) or base.id not in class_map:
            continue

         names.update( cls.defined_class_fields( class_map[ base.id ], class_map, seen ) )

      return names


   @classmethod
   def instance_attribute_targets( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( node, ast.Assign ):
         targets = node.targets
      elif isinstance( node, ( ast.AnnAssign, ast.AugAssign ) ):
         targets = [ node.target ]
      else:
         return []

      attributes: list[ ast.Attribute ] = []

      for target in targets:
         attributes.extend( cls.self_attribute_targets( target ) )

      return attributes


   @classmethod
   def self_attribute_targets( cls, target: ast.AST ) -> list[ ast.Attribute ]:
      if isinstance( target, ast.Attribute ) and isinstance( target.value, ast.Name ):
         if target.value.id == 'self':
            return [ target ]

         return []

      if isinstance( target, ( ast.Tuple, ast.List ) ):
         attributes: list[ ast.Attribute ] = []

         for element in target.elts:
            attributes.extend( cls.self_attribute_targets( element ) )

         return attributes

      return []


   @classmethod
   def method_instance_attributes( cls, node: ast.AST ) -> list[ ast.Attribute ]:
      attributes: list[ ast.Attribute ] = []

      for child in ast.iter_child_nodes( node ):
         if isinstance( child, ast.ClassDef ):
            continue

         attributes.extend( cls.instance_attribute_targets( child ) )
         attributes.extend( cls.method_instance_attributes( child ) )

      return attributes


   @classmethod
   def check_class_field_assignments(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      class_map = {
         node.name: node
         for node in ast.walk( tree )
         if isinstance( node, ast.ClassDef )
      }
      violations: list[ HouseStyleViolation ] = []

      for node in class_map.values():
         defined = cls.defined_class_fields( node, class_map, set() )
         reported: set[ str ] = set()

         for item in node.body:
            if not isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
               continue

            for attribute in cls.method_instance_attributes( item ):
               if attribute.attr in defined or attribute.attr in reported:
                  continue

               reported.add( attribute.attr )
               HouseStyleViolationReporter.add_violation(
                  violations,
                  path,
                  attribute.lineno,
                  attribute.col_offset + 1,
                  AppStringProvider.format(
                     'lint.messages.defineBeforeAssign',
                     name=attribute.attr ),
               )

      return violations


   @classmethod
   def check_file(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      return [
         *cls.check_module_level_class_assignments( path, tree ),
         *cls.check_class_field_assignments( path, tree ),
      ]
