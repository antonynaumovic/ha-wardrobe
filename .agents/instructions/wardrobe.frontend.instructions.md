---
name: "Wardrobe Panel"
description: "The sidebar panel: its TypeScript source, the committed bundle, and the websocket and HTTP API it uses"
applyTo: "frontend/**, custom_components/wardrobe/frontend/**"
paths:
  - "frontend/**"
  - "custom_components/wardrobe/frontend/**"
---

# Wardrobe panel

- **The panel's source is the repository root's `frontend/`** (TypeScript and Lit, bundled by esbuild). Its built
  bundle, `custom_components/wardrobe/frontend/wardrobe-panel.js`, is committed so installing needs no build tools.
  Never edit the bundle by hand. `script/lint` rebuilds it, and `script/lint-check` fails while it does not match the
  source, so commit the rebuilt bundle with every source change.
- **Every operation the panel performs is a websocket command** in `custom_components/wardrobe/frontend/websocket/`,
  named `wardrobe/...`, except adding a Photo, which goes through the HTTP view in `photo_view.py`. The panel never
  reads or writes the catalogue any other way.
- **A command runs against the loaded catalogue through `catalogue_command`**, which turns a refusal into an error whose
  code and translation key are the refusal's, so the panel can show it translated. Do not catch catalogue errors in
  a command yourself.
- **Photos reach an `<img>` only through a signed address** (`auth/sign_path`); the Photo view itself requires a login.
- **Panel elements must not define methods named like `HTMLElement` ones** (`remove`, `matches`, `focus`, `click`):
  they replace the DOM's own and break Lit and the browser in ways the panel does not show.
- **The panel is shown to every user**; there are no admin-only operations in the Wardrobe.

Source: docs/development/decisions/20261205-integration-with-custom-panel.md
