from __future__ import annotations

from ..data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from ...shared.calendar_dates import CalendarDates
from ...shared.weekday_flags import WeekdayFlags


class GuardiansTalkWeekdayTimeResolver():
   @classmethod
   def weekday_flags(
         cls,
         schedule_record: GuardiansTalkScheduleRecord ) -> WeekdayFlags:
      return WeekdayFlags(
         schedule_record.monday,
         schedule_record.tuesday,
         schedule_record.wednesday,
         schedule_record.thursday,
         schedule_record.friday,
         schedule_record.saturday,
         schedule_record.sunday,
      )


   @classmethod
   def includes_weekday(
         cls,
         schedule_record: GuardiansTalkScheduleRecord,
         weekday: int ) -> bool:
      return CalendarDates.schedule_includes_weekday(
         weekday,
         cls.weekday_flags( schedule_record ) )
