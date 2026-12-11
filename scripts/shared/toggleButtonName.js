export class ToggleButtonName {
   static apply(button, name, isPressed) {
      button.setAttribute('aria-label', name);
      button.setAttribute('aria-pressed', String(isPressed));
   }
}
