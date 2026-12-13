from __future__ import annotations

from dataclasses import replace

from ..results.itinerary_save_result import ItinerarySaveResult
from ...shared.enums import ItineraryErrorType


class ItinerarySuppressedWarningsBuilder():
   @classmethod
   def append_suppressed_warning(
         cls,
         suppressed_warnings: list[ ItineraryErrorType ],
         error_type: ItineraryErrorType ) -> None:
      if error_type not in suppressed_warnings:
         suppressed_warnings.append( error_type )


   @classmethod
   def with_suppressed_warnings(
         cls,
         result: ItinerarySaveResult,
         suppressed_warnings: list[ ItineraryErrorType ] ) -> ItinerarySaveResult:
      if not suppressed_warnings:
         return result

      combined = [
         *dict.fromkeys( ( *result.suppressed_warnings, *suppressed_warnings ) ),
      ]

      return replace( result, suppressed_warnings=combined )
