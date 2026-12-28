import { OpeningScheduleOverlapErrorType } from '../../shared/enums/openingScheduleOverlapErrorType.js';

export class OpeningScheduleChecker {
   static resultHasOpeningScheduleOverlap(result) {
      return (
         result?.errorType === OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE
         || result?.error_type === OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE
      );
   }
}
