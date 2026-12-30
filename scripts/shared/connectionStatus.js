import { Strings } from '../strings.js';

export class ConnectionStatus {
   static element = null;
   static timer = null;

   static reportFailure() {
      if (!ConnectionStatus.element) {
         ConnectionStatus.element = document.createElement('div');
         ConnectionStatus.element.className = 'connection-status';
         ConnectionStatus.element.setAttribute('popover', 'manual');
         ConnectionStatus.element.setAttribute('role', 'status');
         document.body.appendChild(ConnectionStatus.element);
      }

      const element = ConnectionStatus.element;
      const nav = document.querySelector('nav');
      const bottom = nav ? Math.max(0, window.innerHeight - nav.getBoundingClientRect().top) : 0;

      element.textContent = Strings.common.couldNotReachServer;
      element.style.bottom = `${bottom + 12}px`;
      element.showPopover();
      clearTimeout(ConnectionStatus.timer);
      ConnectionStatus.timer = setTimeout(ConnectionStatus.hide, 6000);
   }

   static hide() {
      if (!ConnectionStatus.element) {
         return;
      }

      clearTimeout(ConnectionStatus.timer);
      ConnectionStatus.element.hidePopover();
   }
}
