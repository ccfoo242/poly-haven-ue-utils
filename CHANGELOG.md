# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Converted the repository into a Content-Only Unreal Engine Plugin (`PolyHavenUEUtils.uplugin`) with automatic dependencies on `PythonScriptPlugin` and `EditorScriptingUtilities`.
- Updated Master Material lookup path in `import_polyhaven_model.py` from `/Game/PolyHaven/Materials` to `/PolyHavenUEUtils/Materials`.
- Updated GitHub release workflow to stamp `.uplugin` version metadata and package releases as a drop-in `PolyHavenUEUtils/` plugin folder.
- Miscellaneous texture settings and master material fixes

### Planned

- Poly Haven PBR Texture Set importer.
- Poly Haven HDRI importer.

## [0.1.0] - 2026-12-13

### Added

- **3D Model (FBX) Importer** (`Content/Python/import_polyhaven_model.py`):
  - One-click folder import for extracted Poly Haven FBX model packages.
  - Automatic Master Material variant detection (`Simple`, `Emissive`, `Displacement`, `Alpha`, `DispAlpha`).
  - Multi-material slot support with prefix-based texture grouping.
  - Static Mesh (`SM_`) and Skeletal Mesh (`SK_`) import support via Unreal's Interchange pipeline.
  - Automatic texture compression and sRGB configuration (`TC_Normalmap`, `TC_Masks`, green-channel flip for OpenGL normals).
  - Automatic cleanup of auto-generated default FBX materials.
- **Level Editor Toolbar Integration** (`Content/Python/init_unreal.py`):
  - Registers an **Import PH Model** button in the Level Editor toolbar on editor startup.
- **Master Materials & Functions (UE 5.8+)** (`Content/PolyHaven/Materials/`):
  - `M_PolyHavenSimple`, `M_PolyHavenEmissive`, `M_PolyHavenDisplacement`, `M_PolyHavenAlpha`, `M_PolyHavenDispAlpha`, and `MF_ScaleNormal`.
