from __future__ import annotations

from typing import TypeAlias

from ...attraction_schedule_item_key import AttractionScheduleItemKey
from ....walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


class ListedScheduleItemKey():
   Key: TypeAlias = ViewingSpotNameKey | AttractionScheduleItemKey
