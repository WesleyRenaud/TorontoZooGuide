from __future__ import annotations

from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_namespace_file_selection import PythonNamespaceFileSelection
from tools.lint.python_namespace_holder_modules import PythonNamespaceHolderModules
from tools.lint.python_namespace_import_style import PythonNamespaceImportStyle


class PythonNamespaceStyle():
   ROOT = ProjectRoot.find()
   DEFAULT_INCLUDE = [ 'api/**/*.py', 'tests/**/*.py', 'tools/checks/**/*.py', 'tools/fix/**/*.py' ]


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      return PythonLintConfig.load_section( cls.ROOT, 'tzg_python_namespace_style' )


   @classmethod
   def collect_violations(
         cls,
         include: list[ str ],
         excluded_patterns: list[ str ],
         namespace_modules: dict[ str, str ] ) -> list[ str ]:
      violations: list[ str ] = []

      for pattern in include:
         for path in sorted( cls.ROOT.glob( pattern ) ):
            if PythonNamespaceFileSelection.is_excluded_path( path, excluded_patterns ):
               continue

            violations.extend( PythonNamespaceImportStyle.check_file( path, namespace_modules ) )

      return violations


   @classmethod
   def report_violations( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundNamespaceViolations',
         count=len( violations ) ) )
      return 1


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get( 'include', cls.DEFAULT_INCLUDE )
      excluded_patterns = config.get( 'exclude', [] )
      namespace_modules = PythonNamespaceHolderModules.build_namespace_holder_modules( include )

      return cls.report_violations( cls.collect_violations(
         include,
         excluded_patterns,
         namespace_modules ) )


if __name__ == '__main__':
   raise SystemExit( PythonNamespaceStyle.main() )
