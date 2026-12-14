# Poly Haven Utilities for Unreal Engine

A Content-Only Unreal Engine plugin providing Editor Python utilities and Master Materials for importing and setting up [Poly Haven](https://polyhaven.com) assets — **3D Models**, **Textures**, and **HDRIs** — in **Unreal Engine 5.8+**.

## Why?
Totally written with Gemini. I don't normally use Python but wanted a quick way to import Poly Haven assets into UE. I'm also mediocre at UE materials. Which means there's probably a lot of room for improvement. I created multiple master materials that cover all the models I have encountered so far. Any tips or suggestions are welcome.

## Overview

| Asset Type | Status | Description |
| :--- | :--- | :--- |
| **3D Models (FBX)** | Available | One-click folder importer with automatic Material Instance assignment and settings. |
| **Textures (PBR Sets)** | *Planned* | One-click import of Poly Haven PBR texture sets into configured Material Instances. |
| **HDRIs** | *Planned* | Automated `.hdr` import and environment lighting / HDRI Backdrop setup. |

---

## Requirements

* **Unreal Engine 5.8** or newer (`.uasset` files saved in UE 5.8 are not backward-compatible with earlier engine versions).
* No C++ compiler or Visual Studio required (Content-Only plugin — works in Blueprint-only projects).
* Built-in plugin dependencies (**Python Editor Script Plugin** and **Editor Scripting Utilities**) are declared in `PolyHavenUEUtils.uplugin` and enabled automatically when this plugin is enabled.

---

## Repository Structure

```text
PolyHavenUEUtils/
├── PolyHavenUEUtils.uplugin
├── CHANGELOG.md
├── LICENSE
├── README.md
└── Content/
    ├── Materials/
    │   ├── Functions/
    │   │   └── MF_ScaleNormal.uasset
    │   ├── M_PolyHavenAlpha.uasset
    │   ├── M_PolyHavenDispAlpha.uasset
    │   ├── M_PolyHavenDisplacement.uasset
    │   ├── M_PolyHavenEmissive.uasset
    │   └── M_PolyHavenSimple.uasset
    └── Python/
        ├── import_polyhaven_model.py # 3D Model folder importer & material builder script
        └── init_unreal.py            # Registers the Level Editor toolbar button on startup
```

---

## Installation

1. **Install the Plugin into Your Project:**
   * **From a Release ZIP:** Download the latest release `.zip` and extract it into your project's `Plugins/` folder (create `Plugins/` at the root of your Unreal project if it doesn't exist), so the plugin descriptor is at:
     ```text
     <YourProject>/Plugins/PolyHavenUEUtils/PolyHavenUEUtils.uplugin
     ```
   * **From Source (Git):** Clone this repository directly into `<YourProject>/Plugins/PolyHavenUEUtils`.

2. **Enable the Plugin:**
   Restart Unreal Editor. Open **Edit > Plugins**, search for **Poly Haven UE Utils** (under **Importers**), ensure it is enabled, and restart if prompted. Unreal will automatically enable **Python Editor Script Plugin** and **Editor Scripting Utilities**, run `Content/Python/init_unreal.py` on startup, and add the **Import PH Model** button to your Level Editor toolbar.

3. **Configure Destination Path (`import_polyhaven_model.py`):**
   Open `Plugins/PolyHavenUEUtils/Content/Python/import_polyhaven_model.py` and confirm the destination path at the top of the file matches your project:
   ```python
   CONTENT_DEST_ROOT = "/Game/_Game/Models/PolyHaven"
   MASTER_MATERIAL_DIR = "/PolyHavenUEUtils/Materials"
   ```
   **Note:** Your project's `Content` folder is mounted at `/Game`. For example, to save imported models under `Content/MyModels`, set `CONTENT_DEST_ROOT = "/Game/MyModels"`. The plugin's Master Materials live under `/PolyHavenUEUtils/Materials` (visible in the Content Browser when **Settings > Show Plugin Content** is enabled).

---

## 1. 3D Model Importer (FBX)

Select any downloaded Poly Haven model folder and the script automatically imports the mesh and textures, sets proper linear/normal compression flags, picks the right Master Material variant per material slot, creates configured Material Instances, and assigns them to the mesh.

### Features

* **One-Click Toolbar Button:** Adds an **Import Model** button directly to the Level Editor toolbar.
* **Automatic Shader Variant Detection:** Inspects each material slot's texture maps (`_diff_`, `_arm_`, `_nor_dx_`/`_nor_gl_`, `_emissive_`, `_disp_`, `_alpha_`) and parents each Material Instance to the matching Master Material:
  * `M_PolyHavenSimple`
  * `M_PolyHavenEmissive`
  * `M_PolyHavenDisplacement`
  * `M_PolyHavenAlpha`
  * `M_PolyHavenDispAlpha`
* **Multi-Material Slot Support:** Groups textures by prefix so multi-material assets (e.g., lamp body + glass) receive separate, properly matched Material Instances without prefix collisions.
* **Static & Rigged Mesh Support:** Uses Unreal's Interchange pipeline to combine multi-part static props into a single `SM_` Static Mesh, or preserve rigged armatures as a single `SK_` Skeletal Mesh with its Skeleton intact.
* **Automatic Texture Setup:** Configures `TC_Normalmap` (with green-channel flip for OpenGL normals) and `TC_Masks` (linear/sRGB off) for ARM, displacement, and alpha maps.
* **Clean Content Browser:** Suppresses/removes auto-generated default FBX materials so only your clean `MI_*` Material Instances remain.

### Usage

1. On [Poly Haven](https://polyhaven.com), select **ZIP** format in the download section, and check **FBX**, **AOR**, **Diffuse**, **DX Normal**, and if available, **Alpha**, **Emissive**, and **Displacement**. Some models have multiple materials, make sure you check those textures as well. Select the texture size and click Download. 
1. Since I always unzip to a folder with the same name as the zip, I get this folder structure:
   ```text
   hanging_industrial_lamp_4k/
   ├── hanging_industrial_lamp_4k.fbx
   └── textures/
       ├── hanging_industrial_lamp_diff_4k.exr
       ├── hanging_industrial_lamp_arm_4k.exr
       ├── hanging_industrial_lamp_nor_dx_4k.exr
       └── ...
   ```
2. Click the **Import Model** button in the Unreal Level Editor toolbar (or run `Content/Python/import_polyhaven_model.py` via **Tools > Execute Python Script**).
3. Select the extracted model folder (e.g., `hanging_industrial_lamp_4k`).
4. The imported mesh (`SM_*` or `SK_*`), configured Material Instances (`MI_*`), and textures will appear in the folder specified in `CONTENT_DEST_ROOT` at the top of the Python script.

---

## 2. Texture Importer *(Coming Soon)*

> **Placeholder:** Documentation and scripts for standalone Poly Haven PBR texture sets will be added here.

Planned capabilities:
* Import extracted Poly Haven texture folders (`_diff_`, `_arm_`, `_nor_dx_`/`_nor_gl_`, `_disp_`, etc.).
* Automatically configure texture compression and sRGB flags.
* Generate ready-to-use `MI_*` Material Instances parented to the appropriate Poly Haven Master Material.

---

## 3. HDRI Importer *(Coming Soon)*

> **Placeholder:** Documentation and scripts for Poly Haven HDRI environments will be added here.

Planned capabilities:
* Import Poly Haven `.hdr` cubemap textures with proper settings.

---

## Credits & License

* Master Materials and Python automation scripts are licensed under the **MIT License** (see `LICENSE`).
* Built for assets from [Poly Haven](https://polyhaven.com).
