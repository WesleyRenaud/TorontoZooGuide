from __future__ import annotations

from typing import NamedTuple

from api.models import Event
from tools.checks.website_zoo_event import WebsiteZooEvent


class ZooEventFixResult( NamedTuple ):
   saved: list[ WebsiteZooEvent ]
   removed: list[ Event ]
