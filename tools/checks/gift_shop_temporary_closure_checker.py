from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.giftshops.data_access.gift_shop_provider import GiftShopProvider
from api.shared.enums.item_type import ItemType
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .gift_shop_detail_image import GiftShopDetailImage
from .temporary_closure_run import TemporaryClosureRun
from tools.fix.gift_shop_temporary_closure_fixer import GiftShopTemporaryClosureFixer


class GiftShopTemporaryClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.temporaryGiftShop.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return TemporaryClosureRun.check(
         database,
         today,
         GiftShopProvider.fetch_gift_shop_names,
         GiftShopProvider.fetch_gift_shop_schedule_override_records,
         'gift_shop',
         ItemType.GIFT_SHOP,
         GiftShopDetailImage.source,
         GiftShopTemporaryClosureFixer.apply,
         'temporaryGiftShop',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( GiftShopTemporaryClosureChecker.main() )
