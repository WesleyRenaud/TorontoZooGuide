from __future__ import annotations

from typing import NamedTuple

from ...shared.enums import ScheduleItemKind


class AnimalMasterRouteStopKey( NamedTuple ):
   kind: ScheduleItemKind
   species: str
   exhibit: str
   name: str | None
