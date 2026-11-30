export class DecorativeImage {
   static DECORATIVE_ALT = '';

   static mark(image) {
      image.alt = DecorativeImage.DECORATIVE_ALT;
   }
}
