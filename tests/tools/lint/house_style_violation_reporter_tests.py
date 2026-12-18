from __future__ import annotations

from pathlib import Path

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter

RELATIVE_FILE = 'api/sample.py'
OUTSIDE_FILE = '/elsewhere/sample.py'
MESSAGE = 'message'
LINE = 3
COLUMN = 5


def Test_GetDisplayPath_TestProjectFile_ExpectRelativePath() -> None:
   path = HouseStyleViolationReporter.ROOT / RELATIVE_FILE

   assert HouseStyleViolationReporter.get_display_path( path ) == RELATIVE_FILE


def Test_GetDisplayPath_TestOutsideFile_ExpectAbsolutePath() -> None:
   path = Path( OUTSIDE_FILE )

   assert HouseStyleViolationReporter.get_display_path( path ) == OUTSIDE_FILE


def Test_AddViolation_TestProjectFile_ExpectAppendedViolation() -> None:
   violations: list[ HouseStyleViolation ] = []
   path = HouseStyleViolationReporter.ROOT / RELATIVE_FILE

   HouseStyleViolationReporter.add_violation(
      violations,
      path,
      LINE,
      COLUMN,
      MESSAGE )

   assert violations == [
      HouseStyleViolation( RELATIVE_FILE, LINE, COLUMN, MESSAGE ),
   ]
