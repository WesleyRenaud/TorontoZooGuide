from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path


class SeasonalClosureRun():
   @staticmethod
   def check(
         database: Path,
         today: date,
         ramp_down: Callable[ [ Path, date ], int ],
         ramp_up: Callable[ [ Path, date ], int ],
         app_only: Callable[ [ Path, date ], int ] ) -> int:
      return (
         ramp_down( database, today )
         + ramp_up( database, today )
         + app_only( database, today )
      )
