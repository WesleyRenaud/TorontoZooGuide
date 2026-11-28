export class TooltipNoticeAnnouncer {
   static createLiveRegion() {
      const liveRegion = document.createElement('div');
      liveRegion.className = 'sr-only';
      liveRegion.setAttribute('role', 'status');
      liveRegion.setAttribute('aria-live', 'polite');
      liveRegion.setAttribute('aria-atomic', 'true');
      return liveRegion;
   }

   static createTooltipNoticeAnnouncer({ tooltipEl }) {
      const pageRegion = TooltipNoticeAnnouncer.createLiveRegion();
      const dialogRegion = TooltipNoticeAnnouncer.createLiveRegion();

      document.body.appendChild(pageRegion);

      function attachToDialog() {
         tooltipEl.appendChild(dialogRegion);
      }

      function announceInPage(notice) {
         pageRegion.textContent = notice;
      }

      function announceInDialog(notice) {
         dialogRegion.textContent = notice;
      }

      function clear() {
         pageRegion.textContent = '';
         dialogRegion.textContent = '';
      }

      return { attachToDialog, announceInPage, announceInDialog, clear };
   }
}
