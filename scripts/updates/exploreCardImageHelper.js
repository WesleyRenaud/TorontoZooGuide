import { DetailImageBuilder } from '../assets/detailImageBuilder.js';

export class ExploreCardImageHelper {
   static IMAGE_CLASS = 'explore-event-image';


   static createImageEl(imageDirectory, name) {
      const imageEl = document.createElement('img');
      imageEl.className = ExploreCardImageHelper.IMAGE_CLASS;
      imageEl.alt = name;
      imageEl.src = DetailImageBuilder.buildDetailImageSrc(imageDirectory, name, {
         basePath: `../${DetailImageBuilder.BASE_PATH}`,
      });
      imageEl.addEventListener('error', () => {
         imageEl.remove();
      }, { once: true });

      return imageEl;
   }
}
