import { Strings } from '../strings.js';

export class ConnectionStatus {
   static element = null;
   static announcement = null;
   static timer = null;
   static announcementTimer = null;

   static reportFailure() {
      if (!ConnectionStatus.element) {
         ConnectionStatus.element = document.createElement('div');
         ConnectionStatus.element.className = 'connection-status';
         ConnectionStatus.element.setAttribute('popover', 'manual');
         ConnectionStatus.element.textContent = Strings.common.couldNotReachServer;
         document.body.appendChild(ConnectionStatus.element);

         ConnectionStatus.announcement = document.createElement('div');
         ConnectionStatus.announcement.className = 'sr-only';
         ConnectionStatus.announcement.setAttribute('role', 'status');
         document.body.appendChild(ConnectionStatus.announcement);
      }

      const element = ConnectionStatus.element;
      const nav = document.querySelector('nav');
      const bottom = nav ? Math.max(0, window.innerHeight - nav.getBoundingClientRect().top) : 0;

      element.style.bottom = `${bottom + 12}px`;

      if (element.matches(':popover-open')) {
         for (const animation of element.getAnimations()) {
            animation.currentTime = 0;
         }
      }
      else {
         element.showPopover();
      }

      ConnectionStatus.announcement.textContent = '';
      clearTimeout(ConnectionStatus.announcementTimer);
      ConnectionStatus.announcementTimer = setTimeout(() => {
         ConnectionStatus.announcement.textContent = Strings.common.couldNotReachServer;
      }, 100);

      clearTimeout(ConnectionStatus.timer);
      ConnectionStatus.timer = setTimeout(ConnectionStatus.hide, 6000);
   }

   static hide() {
      if (!ConnectionStatus.element) {
         return;
      }

      clearTimeout(ConnectionStatus.timer);
      clearTimeout(ConnectionStatus.announcementTimer);
      ConnectionStatus.element.hidePopover();
      ConnectionStatus.announcement.textContent = '';
   }
}
