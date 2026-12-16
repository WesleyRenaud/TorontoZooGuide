from __future__ import annotations

from pathlib import Path

from api.request_connection_provider import RequestConnectionProvider
from api.restaurants.coordinators.restaurant_coordinator import RestaurantCoordinator
from tools.checks.check_report import CheckReport
from tools.checks.temporary_closure_change import TemporaryClosureChange
from tools.checks.temporary_closure_plan import TemporaryClosurePlan


class RestaurantTemporaryClosureFixer():
   @classmethod
   def save( cls, change: TemporaryClosureChange ) -> None:
      RestaurantCoordinator.set_restaurant_closure_override(
         restaurant=change.place,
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
