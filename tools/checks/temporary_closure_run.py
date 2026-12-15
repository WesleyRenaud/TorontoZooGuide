from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path

from api.database_connection_provider import DatabaseConnectionProvider
from api.shared.enums.item_type import ItemType
from api.shared.schedule_override_record import ScheduleOverrideRecord
from api.types import Types
from .temporary_closure_change import TemporaryClosureChange
from .temporary_closure_check import TemporaryClosureCheck
from .temporary_closure_plan import TemporaryClosurePlan
from .temporary_closure_reader import TemporaryClosureReader
from .website_page import WebsitePage


class TemporaryClosureRun():
   @classmethod
   def stored(
         cls,
         records: list[ ScheduleOverrideRecord ],
         place: str,
         kind: ItemType,
         image: Callable[ [ str ], str ] ) -> list[ TemporaryClosureChange ]:
      rows = []

      for record in records:
         if not record.is_closed:
            continue

         name = getattr( record, place )
         rows.append( TemporaryClosureChange(
            name,
            record.override_message or '',
            kind,
            TemporaryClosurePlan.as_date( record.override_start_date ),
            TemporaryClosurePlan.as_date( record.override_end_date ),
            image( name ),
         ) )

      return rows


   @classmethod
   def check(
         cls,
         database: Path,
         today: date,
         names: Callable[ [ Types.Connection ], list[ str ] ],
         records: Callable[ [ Types.Connection ], list[ ScheduleOverrideRecord ] ],
         place: str,
         kind: ItemType,
         image: Callable[ [ str ], str ],
         apply: Callable[ [ Path, TemporaryClosurePlan ], None ],
         report: str ) -> int:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         listed = names( connection )
         stored = cls.stored( records( connection ), place, kind, image )
      finally:
         connection.close()

      notices = TemporaryClosureReader.read(
         WebsitePage.fetch_text( WebsitePage.url( WebsitePage.ALERTS ) ),
         {
            name: image( name )
            for name in listed
         },
         kind,
         today,
      )
      plan = TemporaryClosurePlan.build( notices, stored, today )
      apply( database, plan )
      return TemporaryClosureCheck.run( report, plan, today )
