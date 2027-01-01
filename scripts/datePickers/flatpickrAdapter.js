import { Strings } from '../strings.js';

export class FlatpickrAdapter {
   static initFlatpickr(inputEl, options = {}) {
      if (!inputEl) return null;

      try {
         const fpFn = window.flatpickr;

         if (typeof fpFn !== 'function') {
            console.warn(Strings.common.flatpickrUnavailable);
            return null;
         }

         return fpFn(inputEl, {
            allowInput: true,
            clickOpens: true,
            monthSelectorType: 'static',
            ...options
         });
      }
      catch (err) {
         console.error(Strings.common.flatpickrInitFailed, err);
         return null;
      }
   }
}
