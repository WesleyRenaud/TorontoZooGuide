from __future__ import annotations

from typing import NamedTuple

from .loop_schedule_slot import LoopScheduleSlot


class AssignedLoopSlots( NamedTuple ):
   slots: list[ LoopScheduleSlot ]
   cursor_seconds: int
