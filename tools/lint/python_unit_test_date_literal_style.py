from __future__ import annotations

import ast
from datetime import date
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_docstring_constants import PythonDocstringConstants


class PythonUnitTestDateLiteralStyle():
   DISPLAY_CLOCK_RE = re.compile(
      r'(?<!\d)(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)? [AP]M\b' )
   DISPLAY_CLOCK_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   DISPLAY_DATE_RE = re.compile(
      r'(?<![A-Za-z])(?:January|February|March|April|May|June|July|August|'
      r'September|October|November|December) \d{1,2}, \d{4}' )
   DISPLAY_DATE_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   DATE_KEY_RE = re.compile( r'(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)' )
   DATE_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )
   TIME_KEY_RE = re.compile(
      r'(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d]| ?[AaPp][Mm])' )
   TIME_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )


   @classmethod
   def string_literals( cls, tree: ast.AST ) -> list[ ast.Constant ]:
      skipped = PythonDocstringConstants.docstring_constant_ids( tree )
      literals: list[ ast.Constant ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         literals.append( node )

      return literals


   @classmethod
   def match_line( cls, node: ast.Constant, match: re.Match[ str ] ) -> int:
      return node.lineno + node.value.count( '\n', 0, match.start() )


   @classmethod
   def check_display_clocks( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      if display_path in cls.DISPLAY_CLOCK_ORACLES:
         return []

      violations: list[ str ] = []

      for node in cls.string_literals( tree ):
         for match in cls.DISPLAY_CLOCK_RE.finditer( node.value ):
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDisplayClock',
               path=display_path,
               line=cls.match_line( node, match ),
               value=repr( match.group( 0 ) ),
               helper='DateValues.display_time_string' ) )

      return violations


   @classmethod
   def check_display_dates( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      if display_path in cls.DISPLAY_DATE_ORACLES:
         return []

      violations: list[ str ] = []

      for node in cls.string_literals( tree ):
         for match in cls.DISPLAY_DATE_RE.finditer( node.value ):
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDisplayDate',
               path=display_path,
               line=cls.match_line( node, match ),
               value=repr( match.group( 0 ) ),
               helper='DateValues.display_date_string' ) )

      return violations


   @classmethod
   def date_key_is_real( cls, text: str ) -> bool:
      year_text, month_text, day_text = text.split( '-' )

      try:
         value = date( int( year_text ), int( month_text ), int( day_text ) )
      except ValueError:
         return False

      return value.isoformat() == text


   @classmethod
   def check_date_keys( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      if display_path in cls.DATE_KEY_ORACLES:
         return []

      violations: list[ str ] = []

      for node in cls.string_literals( tree ):
         for match in cls.DATE_KEY_RE.finditer( node.value ):
            key = match.group( 0 )

            if not cls.date_key_is_real( key ):
               continue

            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenDateKey',
               path=display_path,
               line=cls.match_line( node, match ),
               value=repr( key ),
               helper='DateValues.date_key_string' ) )

      return violations


   @classmethod
   def check_time_keys( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      if display_path in cls.TIME_KEY_ORACLES:
         return []

      violations: list[ str ] = []

      for node in cls.string_literals( tree ):
         for match in cls.TIME_KEY_RE.finditer( node.value ):
            violations.append( AppStringProvider.format(
               'lint.messages.handwrittenTimeKey',
               path=display_path,
               line=cls.match_line( node, match ),
               value=repr( match.group( 0 ) ),
               helper='DateValues.time_key_string' ) )

      return violations
