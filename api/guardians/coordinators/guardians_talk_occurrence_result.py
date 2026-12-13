from __future__ import annotations

from typing import NamedTuple

from ...shared.api_operation_failure import ApiOperationFailure


class GuardiansTalkOccurrenceResult( NamedTuple ):
   success: bool
   failure: ApiOperationFailure | None
