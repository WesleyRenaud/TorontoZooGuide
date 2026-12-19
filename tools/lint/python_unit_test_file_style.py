from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.shared.text_values import TextValues
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.production_prefix import ProductionPrefix


class PythonUnitTestFileStyle():
   PRODUCTION_PREFIXES = (
      ( 'tests/api/', 'api' ),
      ( 'tests/tools/checks/', 'tools/checks' ),
      ( 'tests/tools/', 'tools' ),
   )
   SUPPORT_FILE_NAMES = ( 'conftest.py', '__init__.py' )
   TEST_FILE_SUFFIX = '_tests.py'


   @classmethod
   def production_prefix( cls, test_path: Path ) -> ProductionPrefix | None:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      for test_prefix, production in cls.PRODUCTION_PREFIXES:
         if display_path.startswith( test_prefix ):
            return ProductionPrefix( test_prefix, production )

      return None


   @classmethod
   def expected_production_file( cls, test_path: Path ) -> Path:
      test_prefix, production = cls.production_prefix( test_path )
      stem = test_path.name[ : -len( cls.TEST_FILE_SUFFIX ) ]
      relative_parent = test_path.relative_to( HouseStyleViolationReporter.ROOT / test_prefix ).parent

      return HouseStyleViolationReporter.ROOT / production / relative_parent / f'{ stem }.py'


   @classmethod
   def check_test_file_names( cls, test_paths: list[ Path ] ) -> list[ str ]:
      violations: list[ str ] = []
      production_to_tests: dict[ str, list[ str ] ] = {}

      for test_path in test_paths:
         display_path = HouseStyleViolationReporter.get_display_path( test_path )

         if cls.production_prefix( test_path ) == None:
            continue

         if test_path.name in cls.SUPPORT_FILE_NAMES:
            continue

         if not test_path.name.endswith( cls.TEST_FILE_SUFFIX ):
            violations.append( AppStringProvider.format(
               'lint.messages.testsMustEndWithTestsPy',
               path=display_path ) )
            continue

         production_file = cls.expected_production_file( test_path )
         production_display_path = HouseStyleViolationReporter.get_display_path( production_file )

         if not production_file.exists():
            violations.append( AppStringProvider.format(
               'lint.messages.expectedProductionFile',
               path=display_path,
               productionPath=production_display_path ) )
            continue

         production_to_tests.setdefault(
            production_display_path,
            [] ).append( display_path )

      for production_display_path, test_display_paths in production_to_tests.items():
         if len( test_display_paths ) > 1:
            violations.append( AppStringProvider.format(
               'lint.messages.multipleTestFiles',
               path=production_display_path,
               tests=TextValues.join_comma( sorted( test_display_paths ) ) ) )

      return violations
