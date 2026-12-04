from __future__ import annotations

from datetime import date
from pathlib import Path

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.animals.domain.temporary_off_display_animal import TemporaryOffDisplayAnimal
from api.database_connection_provider import DatabaseConnectionProvider
from api.request_connection_provider import RequestConnectionProvider
from tools.checks.check_report import CheckReport
from tools.fix.animal_closure_off_display_extension_fixer import AnimalClosureOffDisplayExtensionFixer


class AnimalTemporaryOffDisplayExtensionFixer():
   @classmethod
   def fix(
         cls,
         database: Path,
         animals: list[ TemporaryOffDisplayAnimal ],
         end: date ) -> list[ str ]:
      if animals == []:
         return []

      connection = DatabaseConnectionProvider.open( str( database ) )
      RequestConnectionProvider.set( connection )

      try:
         for animal in animals:
            AnimalCoordinator.extend_off_display_end(
               species=animal.species,
               exhibit=animal.exhibit,
               viewing_scope=animal.viewing_scope,
               end_date=end.isoformat() )

         lines = [
            AnimalClosureOffDisplayExtensionFixer.line(
               animal.species,
               animal.exhibit,
               animal.viewing_scope,
               end,
            )
            for animal in animals
         ]
         CheckReport.note_fixed( len( lines ) )
         return sorted( lines, key=str.casefold )
      finally:
         RequestConnectionProvider.clear()
         connection.close()
