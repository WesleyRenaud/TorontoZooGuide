from __future__ import annotations

from ...models import GiftShop
from ...shared.name_matching_query_builder import NameMatchingQueryBuilder


class GiftShopsMatchingQueryBuilder():
   @classmethod
   def build(
         cls,
         gift_shops: list[ GiftShop ],
         query: str ) -> list[ GiftShop ]:
      return NameMatchingQueryBuilder.build(
         gift_shops,
         query,
         GiftShop.name_key )
