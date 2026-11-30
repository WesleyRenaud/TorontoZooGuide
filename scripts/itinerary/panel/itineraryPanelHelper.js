import { DecorativeImage } from '../../shared/decorativeImage.js';

export class ItineraryPanelHelper {
   static el(tag, className, text) {
      const node = document.createElement(tag);
      if (className) node.className = className;
      if (text != null) node.textContent = text;
      return node;
   }

   static safeImg(src) {
      const img = document.createElement('img');
      img.src = src;
      DecorativeImage.mark(img);
      img.loading = 'lazy';
      img.onerror = () => { img.style.display = 'none'; };
      return img;
   }
}
