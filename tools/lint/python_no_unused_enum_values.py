from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.enum_value_definition import EnumValueDefinition
from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.unused_enum_value_collector import UnusedEnumValueCollector


class PythonNoUnusedEnumValues():
   ROOT = ProjectRoot.find()


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def unused_enum_value_message( cls, definition: EnumValueDefinition ) -> str:
      return AppStringProvider.format(
         'lint.messages.unusedClass',
         path=cls.get_display_path( definition.path ),
         line=definition.line,
         name=definition.name )


   @classmethod
   def collect_violations( cls ) -> list[ str ]:
      definitions = UnusedEnumValueCollector.collect()
      usage_by_path: dict[ str, str ] = {}
      violations: list[ str ] = []

      for definition in definitions:
         relative_path = UnusedEnumValueCollector.relative_path( definition.path )

         if relative_path not in usage_by_path:
            usage_by_path[ relative_path ] = UnusedEnumValueCollector.usage_text(
               { relative_path } )

         if UnusedEnumValueCollector.member_is_used(
               definition,
               usage_by_path[ relative_path ] ):
            continue

         violations.append( cls.unused_enum_value_message( definition ) )

      return violations


   @classmethod
   def report_violations( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundUnusedEnumValues',
         count=len( violations ) ) )
      return 1


   @classmethod
   def main( cls ) -> int:
      return cls.report_violations( cls.collect_violations() )


if __name__ == '__main__':
   raise SystemExit( PythonNoUnusedEnumValues.main() )
