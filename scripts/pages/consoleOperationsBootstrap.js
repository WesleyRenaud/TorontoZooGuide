import { ConsoleOperationRefsCollector } from '../consoleOperations/bootstrap/consoleOperationRefsCollector.js';
import { ConsoleOperationsPageBootstrap } from './consoleOperationsPageBootstrap.js';
import { ServiceWorkerRegistration } from '../offline/serviceWorkerRegistration.js';
import { PointerFocusMarker } from '../shared/pointerFocusMarker.js';

export class ConsoleOperationsBootstrap {
   static initConsoleOperationsPage() {
      PointerFocusMarker.bindTextInputs();
      ServiceWorkerRegistration.register();

      const workspaceEl = ConsoleOperationsPageBootstrap.getConsoleOperationsWorkspace();

      if (!workspaceEl) {
         console.warn('[consoleOperations] missing #consoleOperationsWorkspace');
         return;
      }

      ConsoleOperationsPageBootstrap.initConsoleOperationPanels(workspaceEl);

      const refs = ConsoleOperationRefsCollector.collectConsoleOperationRefs(document);

      ConsoleOperationsPageBootstrap.initConsoleOperationControllers(refs);
      ConsoleOperationsPageBootstrap.initConsoleOperationDateControls(refs);
   }
}
