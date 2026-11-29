import { TooltipNoticeAnnouncer } from '../../tooltips/tooltipNoticeAnnouncer.js';

export class DayPlannerActionAnnouncer {
   static liveRegion = null;

   static ensureLiveRegion() {
      const existingRegion = DayPlannerActionAnnouncer.liveRegion;

      if (existingRegion !== null && document.body.contains(existingRegion)) {
         return existingRegion;
      }

      const liveRegion = TooltipNoticeAnnouncer.createLiveRegion();
      document.body.appendChild(liveRegion);
      DayPlannerActionAnnouncer.liveRegion = liveRegion;

      return liveRegion;
   }

   static announce(message) {
      const liveRegion = DayPlannerActionAnnouncer.ensureLiveRegion();

      liveRegion.textContent = '';
      DayPlannerActionAnnouncer.setTextAfterScreenReaderSeesEmptyRegion(liveRegion, message);
   }

   static setTextAfterScreenReaderSeesEmptyRegion(liveRegion, message) {
      requestAnimationFrame(() => {
         liveRegion.textContent = message;
      });
   }
}
