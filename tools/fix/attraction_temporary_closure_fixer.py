from __future__ import annotations

from pathlib import Path

from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.request_connection_provider import RequestConnectionProvider
from tools.checks.check_report import CheckReport
from tools.checks.temporary_closure_change import TemporaryClosureChange
from tools.checks.temporary_closure_plan import TemporaryClosurePlan


class AttractionTemporaryClosureFixer():
   @classmethod
   def save( cls, change: TemporaryClosureChange ) -> None:
      AttractionCoordinator.set_attraction_closure_override(
         attraction=change.place,
         start_date=change.start,
         end_date=change.end,
         message=change.message,
      )


   @classmethod
   def apply( cls, database: Path, plan: TemporaryClosurePlan ) -> None:
      if plan.count() == 0:
         return

      with RequestConnectionProvider.connect( database ):
         for change in plan.ended + plan.added + plan.extended:
            cls.save( change )

      CheckReport.note_fixed( plan.count() )
