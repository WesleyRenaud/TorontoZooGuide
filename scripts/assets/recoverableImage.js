import { OfflineRecovery } from '../offline/offlineRecovery.js';

export class RecoverableImage {
   static VISIBILITY_CHANGE_EVENT = 'tzg:imageVisibilityChange';

   static bind(image, src, frame = image, fallbackSrc = null) {
      let fallbackAvailable = Boolean(fallbackSrc);

      const notifyVisibilityChange = () => {
         frame.dispatchEvent(new Event(RecoverableImage.VISIBILITY_CHANGE_EVENT, { bubbles: true }));
      };

      const retry = () => {
         fallbackAvailable = Boolean(fallbackSrc);
         image.src = src;
      };

      image.addEventListener('error', () => {
         if (fallbackAvailable) {
            fallbackAvailable = false;
            image.src = fallbackSrc;
         }
         else {
            frame.style.display = 'none';
            notifyVisibilityChange();
         }

         OfflineRecovery.retryWhenOnline(retry);
      });

      image.addEventListener('load', () => {
         const wasHidden = frame.style.display === 'none';
         frame.style.display = '';

         if (wasHidden) {
            notifyVisibilityChange();
         }
      });

      image.src = src;
   }
}
