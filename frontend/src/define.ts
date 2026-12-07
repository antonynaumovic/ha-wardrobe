// Home Assistant can load a rebuilt bundle into a page that still holds the old one, and a second
// customElements.define of the same name throws. The page keeps the old element until it is reloaded.
export function define(name: string, element: CustomElementConstructor): void {
  if (!customElements.get(name)) {
    customElements.define(name, element);
  }
}
