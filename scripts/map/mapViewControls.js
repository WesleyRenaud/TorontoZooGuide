import { MapStageController } from './mapStageController.js';

export class MapViewControls {
   static PAN_VIEWPORT_FRACTION = 0.25;

   static bind(controls, viewport, panzoom) {
      if (!controls || !panzoom) return;

      const actions = {
         zoomIn: () => panzoom.zoomIn({ animate: false }),
         zoomOut: () => panzoom.zoomOut({ animate: false }),
         reset: () => {
            const fit = MapStageController.fit(viewport);
            if (fit) panzoom.reset({ startX: fit.left, startY: fit.top, animate: false });
         },
         left: () => MapViewControls.pan(panzoom, viewport, -1, 0),
         up: () => MapViewControls.pan(panzoom, viewport, 0, -1),
         down: () => MapViewControls.pan(panzoom, viewport, 0, 1),
         right: () => MapViewControls.pan(panzoom, viewport, 1, 0),
      };

      const buttons = [...controls.querySelectorAll('button[data-map-action]')];
      const firstButton = buttons[0];
      const lastButton = buttons.at(-1);
      let tabStop = firstButton;

      buttons.forEach((button, index) => {
         button.tabIndex = button === firstButton ? 0 : -1;
         button.addEventListener('click', actions[button.dataset.mapAction]);
         button.addEventListener('focus', () => {
            if (tabStop === button) return;

            tabStop.tabIndex = -1;
            button.tabIndex = 0;
            tabStop = button;
         });
         button.addEventListener('keydown', (event) => {
            if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;

            const destination = event.key === 'ArrowRight'
               ? buttons[index + 1] ?? firstButton
               : buttons[index - 1] ?? lastButton;
            event.preventDefault();
            event.stopPropagation();
            destination.focus();
         });
      });
      controls.hidden = false;
   }

   static pan(panzoom, viewport, viewDirectionX, viewDirectionY) {
      const { clientWidth, clientHeight } = viewport;
      const distanceX = clientWidth * MapViewControls.PAN_VIEWPORT_FRACTION;
      const distanceY = clientHeight * MapViewControls.PAN_VIEWPORT_FRACTION;
      const scale = panzoom.getScale();
      const { x, y } = panzoom.getPan();

      // The artwork moves opposite the view. Panzoom scales its translation with the map.
      const mapX = x - viewDirectionX * distanceX / scale;
      const mapY = y - viewDirectionY * distanceY / scale;
      panzoom.pan(mapX, mapY, { animate: false });
   }
}
