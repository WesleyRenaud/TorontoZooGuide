export class RectOverlap {
   static overlaps(a, b) {
      return a.left < b.right
         && a.right > b.left
         && a.top < b.bottom
         && a.bottom > b.top;
   }
}
