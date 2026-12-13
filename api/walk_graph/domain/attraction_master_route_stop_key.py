from __future__ import annotations

from typing import NamedTuple

from ...shared.enums import ScheduleItemKind


class AttractionMasterRouteStopKey( NamedTuple ):
   kind: ScheduleItemKind
   name: str
