from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from ...shared.date_values import DateValues


@dataclass( frozen=True )
class SeasonalOffDisplayAnimal:
   name: str
   is_off_display: bool
   start: date | None
   end: date | None
   off_for_season: bool


   def off_for_season_on( self, today: date ) -> bool:
      if not self.is_off_display or not self.off_for_season:
         return False

      return DateValues.is_date_in_range( today, self.start, self.end )
