from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.method_references import MethodReferences
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_unused_method_candidate_collector import PythonUnusedMethodCandidateCollector
from tools.lint.python_unused_method_file_selection import PythonUnusedMethodFileSelection
from tools.lint.python_unused_method_usage import PythonUnusedMethodUsage
from tools.lint.unused_method_reference_collector import UnusedMethodReferenceCollector


class PythonNoUnusedMethods():
   @classmethod
   def collect_references(
         cls,
         trees: dict[ Path, ast.Module ],
         class_parents: list[ ClassParents ] ) -> MethodReferences:
      references = MethodReferences()

      for tree in trees.values():
         UnusedMethodReferenceCollector(
            { entry.class_name for entry in class_parents },
            references ).visit( tree )

      return references


   @classmethod
   def unused_method_message( cls, method: MethodDefinition ) -> str:
      return AppStringProvider.format(
         'lint.messages.unusedMethod',
         path=PythonLintPaths.get_display_path( method.path, PythonUnusedMethodFileSelection.ROOT ),
         line=method.line,
         owner=method.class_name,
         name=method.name )


   @classmethod
   def collect_violations( cls ) -> list[ str ]:
      trees = PythonUnusedMethodFileSelection.parse_production_trees()
      candidates = PythonUnusedMethodCandidateCollector.collect( trees )
      references = cls.collect_references( trees, candidates.class_parents )
      families = PythonUnusedMethodUsage.class_families( candidates.class_parents )

      return [
         cls.unused_method_message( method )
         for method in candidates.methods
         if not PythonUnusedMethodUsage.is_method_used( method, references, families )
      ]


   @classmethod
   def report_violations( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundUnusedMethods',
         count=len( violations ) ) )
      return 1


   @classmethod
   def main( cls ) -> int:
      return cls.report_violations( cls.collect_violations() )


if __name__ == '__main__':
   raise SystemExit( PythonNoUnusedMethods.main() )
