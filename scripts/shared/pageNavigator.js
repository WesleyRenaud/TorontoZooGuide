import { ConnectionStatus } from './connectionStatus.js';

export class PageNavigator {
   static PRIMARY_BUTTON = 0;
   static SELF_TARGET = '_self';

   static bind() {
      document.addEventListener('click', PageNavigator.handleLinkClick);
   }

   static handleLinkClick(event) {
      const link = event.target.closest('a[href]');

      if (!link || !PageNavigator.isPlainClick(event) || !PageNavigator.isAppPageLink(link)) {
         return;
      }

      event.preventDefault();
      PageNavigator.open(link.href);
   }

   static isPlainClick(event) {
      return event.button === PageNavigator.PRIMARY_BUTTON
         && !event.metaKey
         && !event.ctrlKey
         && !event.shiftKey
         && !event.altKey;
   }

   static isAppPageLink(link) {
      return (!link.target || link.target === PageNavigator.SELF_TARGET)
         && new URL(link.href).origin === window.location.origin;
   }

   static async open(url) {
      const reachable = await fetch(url, { cache: 'no-store' }).then(() => true, () => false);

      if (!reachable) {
         ConnectionStatus.reportFailure();
         return;
      }

      window.location.href = url;
   }
}
