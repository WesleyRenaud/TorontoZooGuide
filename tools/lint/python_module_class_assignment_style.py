from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonModuleClassAssignmentStyle():


   @classmethod
   def module_class_names( cls, tree: ast.AST ) -> set[ str ]:
      return {
         node.name
         for node in tree.body
         if isinstance( node, ast.ClassDef )
      }


   @classmethod
   def assignment_targets( cls, node: ast.AST ) -> list[ ast.expr ]:
      if isinstance( node, ast.Assign ):
         return node.targets

      if isinstance( node, ast.AnnAssign ):
         return [ node.target ]

      return []


   @classmethod
   def class_attribute_target(
         cls,
         target: ast.expr,
         class_names: set[ str ] ) -> ast.Attribute | None:
      if not isinstance( target, ast.Attribute ):
         return None

      if not isinstance( target.value, ast.Name ):
         return None

      if target.value.id not in class_names:
         return None

      return target


   @classmethod
   def assignment_violations(
         cls,
         path: Path,
         node: ast.stmt,
         class_names: set[ str ] ) -> list[ HouseStyleViolation ]:
      violations: list[ HouseStyleViolation ] = []

      for target in cls.assignment_targets( node ):
         attribute = cls.class_attribute_target( target, class_names )

         if attribute == None:
            continue

         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            node.lineno,
            node.col_offset + 1,
            AppStringProvider.format(
               'lint.messages.assignOutsideMethod',
               owner=attribute.value.id,
               name=attribute.attr )
         )

      return violations


   @classmethod
   def check_module_level_class_assignments(
         cls,
         path: Path,
         tree: ast.AST ) -> list[ HouseStyleViolation ]:
      class_names = cls.module_class_names( tree )
      violations: list[ HouseStyleViolation ] = []

      for node in tree.body:
         violations.extend( cls.assignment_violations( path, node, class_names ) )

      return violations
