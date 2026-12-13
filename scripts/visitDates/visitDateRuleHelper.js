export class VisitDateRuleHelper {
   static LOCAL_NOON_HOUR = 12;

   static createInvalidDate() {
      return new Date(Number.NaN);
   }

   static isValidDate(date) {
      return Number.isFinite(date?.getTime?.());
   }

   static createLocalNoonDate(year, monthIndex, day) {
      return new Date(year, monthIndex, day, VisitDateRuleHelper.LOCAL_NOON_HOUR, 0, 0, 0);
   }

   static matchesDateParts(date, {
      year,
      monthIndex,
      day,
   } = {}) {
      return date.getFullYear() === year
         && date.getMonth() === monthIndex
         && date.getDate() === day;
   }
}
