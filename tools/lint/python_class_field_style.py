from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_defined_class_field_collector import PythonDefinedClassFieldCollector
from tools.lint.python_instance_attribute_collector import PythonInstanceAttributeCollector
from tools.lint.python_module_class_assignment_style import PythonModuleClassAssignmentStyle


class PythonClassFieldStyle():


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
         defined = PythonDefinedClassFieldCollector.defined_class_fields( node, class_map, set() )
         reported: set[ str ] = set()

         for item in node.body:
            if not isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
               continue

            for attribute in PythonInstanceAttributeCollector.method_instance_attributes( item ):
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
         *PythonModuleClassAssignmentStyle.check_module_level_class_assignments( path, tree ),
         *cls.check_class_field_assignments( path, tree ),
      ]
