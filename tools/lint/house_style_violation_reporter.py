from __future__ import annotations

from pathlib import Path

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.project_root import ProjectRoot


class HouseStyleViolationReporter():
   ROOT = ProjectRoot.find()


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def add_violation(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         line: int,
         column: int,
         message: str ) -> None:
      violations.append( HouseStyleViolation(
         cls.get_display_path( path ),
         line,
         column,
         message ) )
