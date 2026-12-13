from __future__ import annotations

from ..data_access.wild_encounter_cancellation_record import WildEncounterCancellationRecord
from ..data_access.wild_encounter_schedule_record import WildEncounterScheduleRecord
from ...models import ScheduledOccurrence
from ...shared.date_values import DateValues
from ...shared.scheduled_occurrence_builder import ScheduledOccurrenceBuilder
from ...shared.weekday_flags import WeekdayFlags


class WildEncounterOccurrencesBuilder():
   @classmethod
   def build(
         cls,
         schedule_records: list[ WildEncounterScheduleRecord ],
         cancellation_records: list[ WildEncounterCancellationRecord ],
         days_ahead: int ) -> list[ ScheduledOccurrence ]:
      return ScheduledOccurrenceBuilder.build(
         schedule_records,
         days_ahead=days_ahead,
         start_date=DateValues.parse_date_value( DateValues.today_date_key() ),
         get_time=lambda schedule_record: schedule_record.encounter_time,
         get_weekday_flags=lambda schedule_record: WeekdayFlags(
            schedule_record.monday,
            schedule_record.tuesday,
            schedule_record.wednesday,
            schedule_record.thursday,
            schedule_record.friday,
            schedule_record.saturday,
            schedule_record.sunday,
         ),
         is_cancelled=lambda occurrence_date, encounter_time: (
            cls.is_cancelled(
               cancellation_records,
               occurrence_date,
               encounter_time ) ) )


   @classmethod
   def is_cancelled(
         cls,
         cancellation_records: list[ WildEncounterCancellationRecord ],
         occurrence_date: str,
         encounter_time: str ) -> bool:
      return any(
         cancellation.cancellation_date == occurrence_date
         and cancellation.encounter_time == encounter_time
         for cancellation in cancellation_records
      )
