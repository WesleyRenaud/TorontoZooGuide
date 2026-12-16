from __future__ import annotations

from datetime import date
from typing import Any
from typing import NamedTuple

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.giftshops.data_access.gift_shop_schedule_provider import GiftShopScheduleProvider
from api.giftshops.data_access.gift_shop_schedule_record import GiftShopScheduleRecord
from api.giftshops.scheduling.gift_shop_opening_schedule import GiftShopOpeningSchedule
from api.giftshops.scheduling.gift_shop_schedule_conflict_resolver import GiftShopScheduleConflictResolver
from api.shared.date_values import DateValues
from api.shared.opening_schedule_conflict_saver import OpeningScheduleConflictSaver
from api.shared.opening_schedule_conflict_trimmer import OpeningScheduleConflictTrimmer
from api.types import Types

class SaverCall( NamedTuple ):
   item: GiftShopOpeningSchedule
   fetch_conflicts: Any


class TrimCall( NamedTuple ):
   conflict: GiftShopScheduleRecord
   schedule: GiftShopOpeningSchedule


GIFT_SHOP = TestPlaces.gift_shops.ZOOTIQUE
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Summer hours.'


def _schedule() -> GiftShopOpeningSchedule:
   return GiftShopOpeningSchedule(
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=END_DATE,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      message=MESSAGE )


def _conflict_record() -> GiftShopScheduleRecord:
   return GiftShopScheduleRecord(
      gift_shop=GIFT_SHOP,
      schedule_start_date=START_DATE,
      schedule_end_date=END_DATE,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      holidays_only=False,
      schedule_message=MESSAGE )


def Test_SaveReplacingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule()
   saver_calls: list[ SaverCall ] = []

   def save_replacing_overlaps(
         _conn: Types.Connection,
         item: GiftShopOpeningSchedule,
         *,
         fetch_conflicts: Any,
         delete_conflict: Any,
         insert_or_update: Any,
   ) -> bool:
      saver_calls.append( SaverCall( item, fetch_conflicts ) )
      return True

   monkeypatch.setattr(
      OpeningScheduleConflictSaver,
      'save_replacing_overlaps',
      save_replacing_overlaps )

   result = GiftShopScheduleConflictResolver.save_replacing_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [
      SaverCall( schedule, GiftShopScheduleProvider.fetch_opening_schedule_conflicts ),
   ]


def Test_SaveTrimmingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule()
   saver_calls: list[ GiftShopOpeningSchedule ] = []

   def save_trimming_overlaps(
         _conn: Types.Connection,
         item: GiftShopOpeningSchedule,
         *,
         fetch_conflicts: Any,
         trim_conflict: Any,
         insert_or_update: Any,
   ) -> bool:
      saver_calls.append( item )
      return True

   monkeypatch.setattr(
      OpeningScheduleConflictSaver,
      'save_trimming_overlaps',
      save_trimming_overlaps )

   result = GiftShopScheduleConflictResolver.save_trimming_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [ schedule ]


def Test_TrimConflict_TestConflictAndSchedule_ExpectTrimmerDelegation(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   conflict = _conflict_record()
   schedule = _schedule()
   trim_calls: list[ TrimCall ] = []

   def trim(
         _conn: Types.Connection,
         item: GiftShopScheduleRecord,
         schedule_item: GiftShopOpeningSchedule,
         *,
         delete_conflict: Any,
         update_dates: Any,
         insert_copy: Any,
   ) -> None:
      trim_calls.append( TrimCall( item, schedule_item ) )

   monkeypatch.setattr( OpeningScheduleConflictTrimmer, 'trim', trim )

   GiftShopScheduleConflictResolver.trim_conflict(
      STUB_REQUEST_CONNECTION,
      conflict,
      schedule )

   assert trim_calls == [ TrimCall( conflict, schedule ) ]
