export class DayPlannerTimelineTabOrder {
   static FOCUSABLE_SELECTOR = 'a, button, input, select, textarea, [tabindex], [role="button"]';
   static EXCLUDED_TAB_INDEX = '-1';
   static OBSERVER_OPTIONS = { childList: true, subtree: true };

   static watch(timeline) {
      DayPlannerTimelineTabOrder.excludeFromTabOrder(timeline);
      const observer = new MutationObserver(() => {
         DayPlannerTimelineTabOrder.excludeFromTabOrder(timeline);
      });
      observer.observe(timeline, DayPlannerTimelineTabOrder.OBSERVER_OPTIONS);
   }

   static excludeFromTabOrder(timeline) {
      const focusables = timeline.querySelectorAll(DayPlannerTimelineTabOrder.FOCUSABLE_SELECTOR);

      for (const focusable of focusables) {
         focusable.setAttribute('tabindex', DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
      }
   }
}
