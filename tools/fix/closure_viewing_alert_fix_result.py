from __future__ import annotations

from typing import NamedTuple

from api.animals.status.animal_viewing_alert import AnimalViewingAlert
from tools.checks.closure_viewing_alert import ClosureViewingAlert


class ClosureViewingAlertFixResult( NamedTuple ):
   saved: list[ ClosureViewingAlert ]
   removed: list[ AnimalViewingAlert ]
