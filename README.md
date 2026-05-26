# 🛠️ Blender Addons

A curated collection of lightweight, utility-focused Python addons to streamline workflows inside Blender. 

---

## 📦 Current Addons

### 🎞️ Sprite Sheet Exporter
Converts your 2D / 3D animation sequences directly into game-ready sprite sheet texture atlases without leaving Blender.

#### ✨ Features
* **Automated Rendering:** Renders your active timeline sequence frame-by-frame on a modal loop.
* **Smart Stitching:** Combines individual frames row-by-row into a single layout.
* **Alpha Transparency:** Auto-configures and preserves transparent backgrounds (`RGBA PNG`).
* **Non-Destructive:** Safeguards your existing render output paths and format settings, restoring them cleanly after completion.

#### 🚀 How to Install & Use
1. Copy the script from the `sprite_sheet_exporter` directory.
2. In Blender, navigate to `Edit > Preferences > Add-ons > Install...` or paste it directly into the **Text Editor** and hit run.
3. Define an output path in your Blender **Render Properties** tab first.
4. Open the 3D Viewport Sidebar (`N` key) and look for the **Sprite Export** category tab, or check the **Render** dropdown menu in the top bar.
5. Click **Export Sprite Sheet**.

---

## 🛠️ Installation (General)

1. Download the repository as a `.zip` archive or clone it:
   ```bash
   git clone https://github.com
   ```
2. Open Blender and go to **Edit > Preferences > Add-ons**.
3. Install the specific addon directory folder or script file.

---

## 💡 Contributions & Future Tools

This repository is designed to grow. Planned future utilities include asset management automation tools, material batch-assigners, and quick-rigging helpers. 

Contributions, bug reports, and feature requests are welcome! Open an issue or submit a pull request.

---

## 📄 License
This project is licensed under the GNU General Public License v3.0 (GPL-3.0) - see the [LICENSE](LICENSE) file for details.

