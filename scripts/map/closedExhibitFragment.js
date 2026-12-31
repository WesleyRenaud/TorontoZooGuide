import { ClosedExhibitOverlayHelper } from './closedExhibitOverlayHelper.js';

export class ClosedExhibitFragment {
   static setClosedExhibitOverlaysVisible(closedExhibits) {
      const overlays = ClosedExhibitOverlayHelper.getClosedExhibitOverlays();
      const closedExhibitKeys = ClosedExhibitOverlayHelper.normalizeClosedExhibitKeys(closedExhibits);

      ClosedExhibitOverlayHelper.hideClosedExhibitOverlays(overlays);

      closedExhibitKeys.forEach((key) => {
         ClosedExhibitOverlayHelper.showClosedExhibitOverlay(key);
      });
   }

   static async fetchClosedExhibits(sources, ctx) {
      const src = sources.closedExhibit;

      if (!src?.fetch) {
         return [];
      }

      return ClosedExhibitOverlayHelper.normalizeClosedExhibitKeys(await src.fetch(ctx));
   }
}
