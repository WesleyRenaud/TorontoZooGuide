from __future__ import annotations

import ast
from collections.abc import Callable
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_string_literals import PythonUnitTestStringLiterals


FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
DISPLAY_CLOCK_VALUE = ' '.join( [ '9:30', 'AM' ] )
DISPLAY_DATE_VALUE = ' '.join( [ 'June', '15,', '2026' ] )
DOCSTRING = f"def f() -> None:\n   '{ DISPLAY_DATE_VALUE } { DISPLAY_CLOCK_VALUE }'\n"
LITERALS = f"MODULE_DOC = 1\nVALUE = '{ DISPLAY_DATE_VALUE }'\nCOUNT = 3\nOTHER = '{ DISPLAY_CLOCK_VALUE }'\n"
MULTILINE = f"VALUE = '''multi\n{ DISPLAY_DATE_VALUE }\n{ DISPLAY_CLOCK_VALUE }\n'''\n"
DISPLAY_DATE = f"VALUE = '{ DISPLAY_DATE_VALUE }'\n"
DATE_PATTERN = re.compile( r'[A-Z][a-z]+ \d{1,2}, \d{4}' )
ORACLES = frozenset( { ORACLE } )


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def _values( source: str ) -> list[ str ]:
   return [
      node.value
      for node in PythonUnitTestStringLiterals.string_literals( ast.parse( source ) )
   ]


def _check(
      path: Path,
      source: str,
      is_reportable: Callable[ [ str ], bool ] | None = None ) -> list[ str ]:
   return PythonUnitTestStringLiterals.check_matches(
      path,
      ast.parse( source ),
      DATE_PATTERN,
      ORACLES,
      'lint.messages.handwrittenDisplayDate',
      'DateValues.display_date_string',
      is_reportable )


def Test_StringLiterals_TestDocstring_ExpectDocstringSkipped() -> None:
   assert PythonUnitTestStringLiterals.string_literals( ast.parse( DOCSTRING ) ) == []


def Test_StringLiterals_TestStringLiterals_ExpectLiteralsInWalkOrder() -> None:
   assert _values( LITERALS ) == [ DISPLAY_DATE_VALUE, DISPLAY_CLOCK_VALUE ]


def Test_MatchLine_TestSingleLineString_ExpectLiteralLine() -> None:
   node = PythonUnitTestStringLiterals.string_literals( ast.parse( DISPLAY_DATE ) )[ 0 ]
   match = DATE_PATTERN.search( node.value )

   assert PythonUnitTestStringLiterals.match_line( node, match ) == 1


def Test_MatchLine_TestMultilineString_ExpectMatchLine() -> None:
   node = PythonUnitTestStringLiterals.string_literals( ast.parse( MULTILINE ) )[ 0 ]
   match = re.search( re.escape( DISPLAY_CLOCK_VALUE ), node.value )

   assert PythonUnitTestStringLiterals.match_line( node, match ) == 3


def Test_CheckMatches_TestMatch_ExpectViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert _check( path, DISPLAY_DATE ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenDisplayDate',
         path=path.as_posix(),
         line=1,
         value=repr( DISPLAY_DATE_VALUE ),
         helper='DateValues.display_date_string' ),
   ]


def Test_CheckMatches_TestMultilineString_ExpectMatchLine( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert _check( path, MULTILINE ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenDisplayDate',
         path=path.as_posix(),
         line=2,
         value=repr( DISPLAY_DATE_VALUE ),
         helper='DateValues.display_date_string' ),
   ]


def Test_CheckMatches_TestOracleFile_ExpectNoViolations() -> None:
   assert _check( _oracle_path(), DISPLAY_DATE ) == []


def Test_CheckMatches_TestReportableMatch_ExpectViolation( tmp_path: Path ) -> None:
   assert len( _check( _path( tmp_path ), DISPLAY_DATE, lambda value: True ) ) == 1


def Test_CheckMatches_TestUnreportableMatch_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( _path( tmp_path ), DISPLAY_DATE, lambda value: False ) == []
