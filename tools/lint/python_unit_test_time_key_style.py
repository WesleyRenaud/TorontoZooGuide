from __future__ import annotations

import ast
from pathlib import Path
import re

from tools.lint.python_unit_test_string_literals import PythonUnitTestStringLiterals


class PythonUnitTestTimeKeyStyle():
   TIME_KEY_RE = re.compile(
      r'(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d]| ?[AaPp][Mm])' )
   TIME_KEY_ORACLES = frozenset( {
      'tests/api/shared/date_values_tests.py',
   } )


   @classmethod
   def check_time_keys( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      return PythonUnitTestStringLiterals.check_matches(
         test_path,
         tree,
         cls.TIME_KEY_RE,
         cls.TIME_KEY_ORACLES,
         'lint.messages.handwrittenTimeKey',
         'DateValues.time_key_string' )
