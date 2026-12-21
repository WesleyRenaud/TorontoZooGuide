from __future__ import annotations

import ast
from datetime import date
from pathlib import Path
import re

from tools.lint.python_unit_test_string_literals import PythonUnitTestStringLiterals


class PythonUnitTestDateKeyStyle():
   DATE_KEY_RE = re.compile( r'(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)' )
   DATE_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )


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
      return PythonUnitTestStringLiterals.check_matches(
         test_path,
         tree,
         cls.DATE_KEY_RE,
         cls.DATE_KEY_ORACLES,
         'lint.messages.handwrittenDateKey',
         'DateValues.date_key_string',
         cls.date_key_is_real )
