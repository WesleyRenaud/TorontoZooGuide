from __future__ import annotations

import ast
from pathlib import Path
import re

from tools.lint.python_unit_test_string_literals import PythonUnitTestStringLiterals


class PythonUnitTestDisplayClockStyle():
   DISPLAY_CLOCK_RE = re.compile(
      r'(?<!\d)(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)? [AP]M\b' )
   DISPLAY_CLOCK_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )


   @classmethod
   def check_display_clocks( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      return PythonUnitTestStringLiterals.check_matches(
         test_path,
         tree,
         cls.DISPLAY_CLOCK_RE,
         cls.DISPLAY_CLOCK_ORACLES,
         'lint.messages.handwrittenDisplayClock',
         'DateValues.display_time_string' )
