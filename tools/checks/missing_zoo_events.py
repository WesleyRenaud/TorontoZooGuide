from __future__ import annotations

from typing import NamedTuple

from .website_zoo_event import WebsiteZooEvent


class MissingZooEvents( NamedTuple ):
   added: list[ WebsiteZooEvent ]
   unread: list[ WebsiteZooEvent ]
