# Wardrobe

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)

[![hacs][hacsbadge]][hacs]
![Project Maintenance][maintenance-shield]

<!-- ha-marketplace:exclude-start -->

**✨ Develop in the cloud:** Want to contribute or customize this integration? Open it directly in GitHub Codespaces - no local setup required!

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/antonynaumovic/ha-wardrobe?quickstart=1)

<!-- ha-marketplace:exclude-end -->

## ✨ Features

Keep track of every piece of clothing in your home, and where it is right now, from Home Assistant's sidebar.

- **A Wardrobe page in the sidebar** to browse your clothes as cards with photos, search and filter them, and add or
  edit them.
- **Locations** such as wardrobes, drawers, shelves, the laundry, or "away" for clothes you have lent or packed.
  Moving a piece of clothing is one click.
- **Details for each item:** type and subtype (Trousers › Jeans), owner, a main colour and accent colours, pattern,
  fit, material, brand, size, and a photo.
- **Photos** by upload, by pasting a picture, or from a web address. They are shrunk, kept in your Home Assistant
  config folder (so normal backups include them), and only shown to people who are logged in.
- **Retire** clothes you no longer wear: they leave their location but keep their details, and you can bring them back.
- **Your own lists** of types, subtypes, patterns, fits, materials and brands, starting from sensible defaults. An entry in use cannot be
  deleted, but it can be merged into another.
- **Entities and actions** for dashboards and automations: each piece of clothing is a `select` whose value is its
  location, and each location has a count sensor.

| Platform | Description                                                                                   |
| -------- | --------------------------------------------------------------------------------------------- |
| `select` | One per item that is not retired. Its value is the item's location; choosing another moves it |
| `sensor` | One per location: how many items are in it                                                    |

All of them belong to one **Wardrobe** device.

## 🚀 Quick Start

### Step 1: Install the Integration

**Prerequisites:** Home Assistant 2026.11 or newer, which has the Marketplace built in (**Settings** → **Marketplace**).

In the Marketplace, open this repository and select **Download**. It loads right away, without a restart.

<!-- ha-marketplace:exclude-start -->

Click the button below to open this repository in the Marketplace:

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=antonynaumovic&repository=ha-wardrobe&category=integration)

> [!NOTE]
> The My Home Assistant redirect will first take you to a landing page. Click the button there to open your Home Assistant instance.

<details>
<summary><strong>Manual Installation (Advanced)</strong></summary>

If you prefer not to use the Marketplace:

1. Download the `custom_components/wardrobe/` folder from this repository
2. Copy it to your Home Assistant's `custom_components/` directory
3. Restart Home Assistant

</details>
<!-- ha-marketplace:exclude-end -->

### Step 2: Add the Integration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=wardrobe)

Or go to **Settings** → **Devices & Services** → **Add Integration** and search for "Wardrobe". There is nothing to
fill in: confirm, and **Wardrobe** appears in the sidebar. One Home Assistant has one wardrobe catalogue.

### Step 3: Fill Your Wardrobe

1. Open **Wardrobe** in the sidebar.
2. On the **Locations** tab, add the places your clothes live — a wardrobe, a chest of drawers, the laundry basket.
3. On the **Items** tab, select **Add item**: pick a type and a main colour, and optionally a photo and the rest.
   Leave the name empty and one is made up from the colour, pattern and type, such as "Navy striped Oxford".
4. Move clothes with the location picker on each card, or open a card to edit or retire it.

Everyone who can log in to Home Assistant can see and change the wardrobe.

More detail: [Getting started](docs/user/GETTING_STARTED.md) · [Configuration and actions](docs/user/CONFIGURATION.md) ·
[Examples](docs/user/EXAMPLES.md).

## Actions

### `wardrobe.move_item`

Moves one or more items, chosen as their `select` entities, to a location given by name.

```yaml
action: wardrobe.move_item
target:
  entity_id: select.wardrobe_navy_striped_oxford
data:
  location: Laundry
```

### `wardrobe.move_all`

Moves everything in one location to another — for example the whole laundry back into the wardrobe. It returns how
many items it moved.

```yaml
action: wardrobe.move_all
data:
  from_location: Laundry
  to_location: Bedroom wardrobe
```

## Troubleshooting

### Enable Debug Logging

```yaml
logger:
  default: info
  logs:
    custom_components.wardrobe: debug
```

### Common Issues

- **"There is no location called …"** — an action names a location that does not exist. Names must match exactly,
  apart from upper and lower case.
- **A location or list entry cannot be deleted** — items still use it. Move them elsewhere, or merge the list entry
  into another one.
- **A photo will not load from a web address** — the address must start with `http://` or `https://` and point straight
  at a picture on the public internet, not at a web page that shows one or at a device in your home network.
- **Diagnostics** — **Settings** → **Devices & Services** → **Wardrobe** → ⋮ → **Download diagnostics** gives the whole
  catalogue, with owners, names, sizes and areas removed, for an issue report.

<!-- ha-marketplace:exclude-start -->

## 🤝 Contributing

Contributions are welcome! Please open an issue or pull request if you have suggestions or improvements.

You have two options to set up a development environment — expand below for full details.

<details>
<summary><strong>Development Setup</strong></summary>

Both options provide the same fully-configured environment with Home Assistant, Python 3.14, Node.js LTS, and all necessary tools.

### Option 1: GitHub Codespaces (Recommended) ☁️

Develop directly in your browser without installing anything locally!

1. Click the green **"Code"** button in this repository
2. Switch to the **"Codespaces"** tab
3. Click **"Create codespace on main"**
4. **Wait for setup** (2-3 minutes first time) — everything installs automatically
5. **Review and commit** your changes in the Source Control panel (`Ctrl+Shift+G`)

> [!TIP]
> Codespaces gives you **60 hours/month free** for personal accounts. When you start Home Assistant (`script/develop`), port 8123 forwards automatically.

### Option 2: Local Development with VS Code 💻

#### Prerequisites

You'll need these installed locally:

- **A Docker-compatible container engine** — see options by platform:

  | Option                                                                                                                   | 🍎 macOS | 🐧 Linux | 🪟 Windows | Notes                                                                                                                                                                                                                                     |
  | ------------------------------------------------------------------------------------------------------------------------ | :------: | :------: | :--------: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | [Docker Desktop](https://www.docker.com/products/docker-desktop/)                                                        |    ✅    |    ✅    |     ✅     | **Easiest starting point for all platforms.** GUI-based, well-documented, one installer. Uses WSL2 as default backend on Windows (Hyper-V also available). Installation requires admin rights; daily use does not. Free for personal use. |
  | [OrbStack](https://orbstack.dev/) ⭐                                                                                     |    ✅    |    —     |     —      | **Recommended for macOS** once Docker Desktop feels slow. Starts in ~2s, much lighter on RAM/CPU, full Docker API compatibility. Free for personal use.                                                                                   |
  | [Docker CE](https://docs.docker.com/engine/install/) (native) ⭐                                                         |    —     |    ✅    |     —      | **Recommended for Linux.** Install directly via your package manager — no VM, no GUI, no overhead. Free.                                                                                                                                  |
  | [WSL2](https://learn.microsoft.com/windows/wsl/install) + [Docker CE](https://docs.docker.com/engine/install/ubuntu/) ⭐ |    —     |    —     |     ✅     | **Recommended for Windows** once you're comfortable with WSL2. Docker runs natively inside WSL2 — no GUI overhead. Requires one-time WSL2 setup. Free.                                                                                    |
  | [Rancher Desktop](https://rancherdesktop.io/)                                                                            |    ✅    |    ✅    |     ✅     | Open source by SUSE. GUI-based, uses WSL2 on Windows. Good alternative to Docker Desktop. Free.                                                                                                                                           |
  | [Colima](https://github.com/abiosoft/colima)                                                                             |    ✅    |    ✅    |     —      | CLI-only, very lightweight. Good for terminal-focused workflows. Free.                                                                                                                                                                    |

- **VS Code** with the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
- **Git** — macOS and Linux usually have it already; see below if not, or to get a newer version:
  - **🍎 macOS:** The system Git (`xcode-select --install`) works fine. Recommended: `brew install git` ([Homebrew](https://brew.sh/)) for a current version.
  - **🐧 Linux:** Usually pre-installed. If not: `sudo apt install git` (or your distro's equivalent).
  - **🪟 Windows + WSL2 ⭐:** Install Git _inside WSL2_ with `sudo apt install git`. Git on Windows itself is not needed — VS Code clones and operates entirely within WSL2.
  - **🪟 Windows + Docker Desktop:** Install via `winget install Git.Git` or download [Git for Windows](https://git-scm.com/download/win).
- **Hardware** — the devcontainer runs a full Home Assistant instance including Python tooling:

  |          | Minimum    | Recommended                           |
  | -------- | ---------- | ------------------------------------- |
  | **RAM**  | 8 GB       | 16 GB or more                         |
  | **CPU**  | 4 cores    | 8 cores or more                       |
  | **Disk** | 10 GB free | 20 GB free (SSD strongly recommended) |

> [!TIP]
> **Not sure which Docker option to pick?** Start with [Docker Desktop](https://www.docker.com/products/docker-desktop/) — it works on all platforms, has a GUI, and needs no extra setup. The ⭐ options are faster alternatives once you're comfortable. macOS and Linux offer the best devcontainer experience — containers run with no extra VM layer and file I/O is fast. Windows works well too; this integration uses named container volumes (files live inside WSL2, not on the Windows drive) to keep performance acceptable.

> [!NOTE]
> **New to Dev Containers?** See the [VS Code Dev Containers documentation](https://code.visualstudio.com/docs/devcontainers/containers#_system-requirements) for system requirements and how to install the extension. **Once the extension is installed, you're done** — this repository already ships a complete devcontainer configuration. You don't need to follow the rest of the VS Code guide; the setup steps below are all that's needed.

#### Setup Steps

1. **Clone in a Dev Container:**

   **🍎 macOS / 🐧 Linux:** Clone the repository and open the folder in VS Code → click **"Reopen in Container"** when prompted (or `F1` → **"Dev Containers: Reopen in Container"**).

   **🪟 Windows:** In VS Code, press `F1` → **"Dev Containers: Clone Repository in Named Container Volume..."** and enter the repository URL. This keeps files inside WSL2 for best I/O performance.

2. Wait for the container to build (2-3 minutes first time)

3. **Review and commit** changes in Source Control (`Ctrl+Shift+G`)

4. **Start developing**:

   ```bash
   script/develop  # Home Assistant runs at http://localhost:8123
   ```

> [!NOTE]
> Both Codespaces and local DevContainer provide the exact same experience. The only difference is where the container runs (GitHub's cloud vs. your machine).

### Option 3: Without a Dev Container 🧑‍💻

Claude Code, Codex, OpenCode or GitHub Copilot can work on the repository directly — on your machine or in their
cloud environments. When a session starts, the agent's hook prepares the checkout: in a Claude Code cloud session it
installs everything by itself, and Codex cloud picks up the install command from `AGENTS.md`. Nothing has to be
configured in the cloud environment.

On your own machine, install [mise](https://mise.jdx.dev/getting-started.html) for the pinned tool versions (optional,
the scripts fall back to what is on your `PATH`) and run:

```bash
script/setup/bootstrap  # Python, the tools from mise.toml, Home Assistant and the test dependencies
script/develop          # Home Assistant runs at http://localhost:8123
```

</details>
<!-- ha-marketplace:exclude-end -->

---

## 🤖 AI-Assisted Development

> [!NOTE]
> **Transparency Notice:** This integration was developed with assistance from AI coding agents (Claude). AI
> assistance by itself neither guarantees nor rules out software quality. See [`AI_POLICY.md`](AI_POLICY.md).
>
> - **AI assistance:** predominant — design interview, code, tests and documentation
> - **Human review:** to be stated by the maintainer
> - **Automated tests:** the catalogue rules, Photo handling, entities, actions, websocket commands, HTTP views and
>   panel registration are covered by the pytest suite; the panel's own code is type-checked but has no automated tests
> - **Real-device or service testing:** tried end to end on a development Home Assistant 2026.11.3, including the panel
>   in a browser; not yet used day to day
> - **Work behind it:** a new project, first version
> - **Maturity and known limitations:** first version, before 1.0.0, so breaking changes are still possible. The
>   panel's text is English only. Outfits, asking Assist where something is, and a history of moves are planned, not
>   built.
>
> If you encounter unexpected behavior, please [open an issue](../../issues) on GitHub.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Made with ❤️ by [@antonynaumovic][user_profile]**

---

[commits-shield]: https://img.shields.io/github/commit-activity/y/antonynaumovic/ha-wardrobe.svg?style=for-the-badge
[commits]: https://github.com/antonynaumovic/ha-wardrobe/commits/main
[hacs]: https://www.hacs.xyz/docs/marketplace/
[hacsbadge]: https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge
[license-shield]: https://img.shields.io/github/license/antonynaumovic/ha-wardrobe.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-%40antonynaumovic-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/antonynaumovic/ha-wardrobe.svg?style=for-the-badge
[releases]: https://github.com/antonynaumovic/ha-wardrobe/releases
[user_profile]: https://github.com/antonynaumovic
