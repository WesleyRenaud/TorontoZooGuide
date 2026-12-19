from __future__ import annotations

from pathlib import Path

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_paths import PythonLintPaths


class HouseStyleViolationReporter():
   ROOT = ProjectRoot.find()


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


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
