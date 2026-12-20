from __future__ import annotations

import ast
from pathlib import Path
import re

from tools.lint.python_unit_test_string_literals import PythonUnitTestStringLiterals


class PythonUnitTestDisplayDateStyle():
   DISPLAY_DATE_RE = re.compile(
      r'(?<![A-Za-z])(?:January|February|March|April|May|June|July|August|'
      r'September|October|November|December) \d{1,2}, \d{4}' )
   DISPLAY_DATE_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )


   @classmethod
   def check_display_dates( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      return PythonUnitTestStringLiterals.check_matches(
         test_path,
         tree,
         cls.DISPLAY_DATE_RE,
         cls.DISPLAY_DATE_ORACLES,
         'lint.messages.handwrittenDisplayDate',
         'DateValues.display_date_string' )
