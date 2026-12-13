from __future__ import annotations

from typing import NamedTuple

from ..results.itinerary_save_issue_item import ItinerarySaveIssueItem


class PartitionedOverflowItems( NamedTuple ):
   kept_items: list[ ItinerarySaveIssueItem ]
   dropped_items: list[ ItinerarySaveIssueItem ]
