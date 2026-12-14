import os
import traceback
import tkinter as tk
from tkinter import filedialog
import unreal

# ==============================================================================
# CONFIGURATION - Update these paths and parameter names to match your project
# ==============================================================================
CONTENT_DEST_ROOT = "/Game/_Game/Models/PolyHaven"
MASTER_MATERIAL_DIR = "/PolyHavenUEUtils/Materials"

MASTER_MATERIALS = {
    "simple":     f"{MASTER_MATERIAL_DIR}/M_PolyHavenSimple",
    "emissive":   f"{MASTER_MATERIAL_DIR}/M_PolyHavenEmissive",
    "disp":       f"{MASTER_MATERIAL_DIR}/M_PolyHavenDisplacement",
    "alpha":      f"{MASTER_MATERIAL_DIR}/M_PolyHavenAlpha",
    "disp_alpha": f"{MASTER_MATERIAL_DIR}/M_PolyHavenDispAlpha",
}

# Map Poly Haven filename tokens to your Master Material Texture Parameter Names
PARAM_MAP = {
    "_diff_":     "Diffuse Texture",
    "_arm_":      "ARM Texture",
    "_nor_dx_":   "Normal Map",
    "_nor_gl_":   "Normal Map",
    "_emissive_": "Emissive Texture",
    "_disp_":     "Displacement Texture",
    "_alpha_":    "Alpha Texture",
}

MAP_TOKENS = list(PARAM_MAP.keys())
VALID_TEX_EXTS = {".png", ".exr", ".jpg", ".jpeg"}


def warn_popup(message):
    unreal.log_warning(str(message))
    unreal.EditorDialog.show_message(
        title="Poly Haven Importer Warning",
        message=str(message),
        message_type=unreal.AppMsgType.OK
    )


def error_popup(message):
    unreal.log_error(str(message))
    unreal.EditorDialog.show_message(
        title="Poly Haven Importer Error",
        message=str(message),
        message_type=unreal.AppMsgType.OK
    )


def pick_folder():
    root = tk.Tk()
    root.withdraw()
    root.wm_attributes("-topmost", 1)
    root.focus_force()
    folder = filedialog.askdirectory(parent=root, title="Select Poly Haven Model Folder")
    root.destroy()
    return folder


def choose_master_material(tex_filenames):
    joined = " ".join(f.lower() for f in tex_filenames)
    has_disp = "_disp_" in joined
    has_alpha = "_alpha_" in joined
    has_emissive = "_emissive_" in joined

    if has_disp and has_alpha:
        return MASTER_MATERIALS["disp_alpha"]
    if has_disp:
        return MASTER_MATERIALS["disp"]
    if has_alpha:
        return MASTER_MATERIALS["alpha"]
    if has_emissive:
        return MASTER_MATERIALS["emissive"]
    return MASTER_MATERIALS["simple"]


def get_tex_prefix(tex_name):
    for tok in MAP_TOKENS:
        idx = tex_name.find(tok)
        if idx != -1:
            return tex_name[:idx]
    return tex_name


def import_polyhaven_model_folder(source_folder=None):
    try:
        _run_model_import(source_folder)
    except Exception:
        tb_text = traceback.format_exc()
        if len(tb_text) > 1500:
            tb_text = "...\n" + tb_text[-1500:]
        error_popup(f"An unexpected error occurred:\n\n{tb_text}")


def _run_model_import(source_folder=None):
    if not source_folder:
        source_folder = pick_folder()
    if not source_folder or not os.path.isdir(source_folder):
        warn_popup("No valid folder selected.")
        return

    folder_name = os.path.basename(os.path.normpath(source_folder))
    fbx_path = os.path.join(source_folder, f"{folder_name}.fbx")
    tex_dir = os.path.join(source_folder, "textures")

    if not os.path.isfile(fbx_path):
        # Fallback: grab first .fbx in folder if name doesn't match folder
        fbxs = [f for f in os.listdir(source_folder) if f.lower().endswith(".fbx")]
        if not fbxs:
            error_popup(f"No FBX file found in:\n{source_folder}")
            return
        fbx_path = os.path.join(source_folder, fbxs[0])

    dest_path = f"{CONTENT_DEST_ROOT}/{folder_name}"
    tex_dest_path = f"{dest_path}/Textures"
    unreal.EditorAssetLibrary.make_directory(dest_path)
    unreal.EditorAssetLibrary.make_directory(tex_dest_path)

    # Create a transient InterchangeGenericAssetsPipeline asset so SoftObjectPath can reference it
    transient_pkg = unreal.find_object(None, "/Engine/Transient")
    assets_pipeline = unreal.new_object(
        unreal.InterchangeGenericAssetsPipeline,
        outer=transient_pkg,
        name="PolyHavenTempAssetsPipeline"
    )

    common_meshes = assets_pipeline.get_editor_property("common_meshes_properties")
    common_meshes.set_editor_property("recompute_normals", False)

    mesh_pipeline = assets_pipeline.get_editor_property("mesh_pipeline")
    mesh_pipeline.set_editor_property(
        "combine_static_meshes_behavior",
        unreal.InterchangeCombineStaticMeshesBehavior.ALL
    )
    mesh_pipeline.set_editor_property("import_skeletal_meshes", True)
    mesh_pipeline.set_editor_property(
        "combine_skeletal_meshes_behavior",
        unreal.InterchangeCombineSkeletalMeshesBehavior.BY_SKELETON
    )

    material_pipeline = assets_pipeline.get_editor_property("material_pipeline")
    material_pipeline.set_editor_property("import_materials", False)
    texture_pipeline = material_pipeline.get_editor_property("texture_pipeline")
    if texture_pipeline:
        texture_pipeline.set_editor_property("import_textures", False)

    import_params = unreal.ImportAssetParameters()
    import_params.is_automated = True
    import_params.replace_existing = True
    import_params.override_pipelines = [unreal.SoftObjectPath(assets_pipeline.get_path_name())]

    source_data = unreal.InterchangeManager.create_source_data(fbx_path)
    interchange_mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    interchange_mgr.import_asset(dest_path, source_data, import_params)

    for asset_path in unreal.EditorAssetLibrary.list_assets(dest_path, recursive=False):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if isinstance(asset, unreal.StaticMesh) and not asset.get_name().startswith("SM_"):
            unreal.EditorAssetLibrary.rename_asset(asset_path, f"{dest_path}/SM_{folder_name}")
        elif isinstance(asset, unreal.SkeletalMesh) and not asset.get_name().startswith("SK_"):
            unreal.EditorAssetLibrary.rename_asset(asset_path, f"{dest_path}/SK_{folder_name}")

    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
    tasks = []

    # Queue Texture Import Tasks
    tex_files = []

    if os.path.isdir(tex_dir):
        for fname in os.listdir(tex_dir):
            ext = os.path.splitext(fname)[1].lower()
            if ext in VALID_TEX_EXTS:
                tex_files.append(fname)
                t_task = unreal.AssetImportTask()
                t_task.filename = os.path.join(tex_dir, fname)
                t_task.destination_path = tex_dest_path
                t_task.automated = True
                t_task.replace_existing = True
                t_task.save = False
                tasks.append(t_task)

    if tasks:
        asset_tools.import_asset_tasks(tasks)

    # Fix Texture Settings (Linear for ARM/Disp/Alpha, Normal for Nor, sRGB encoding override for EXR Diffuse)
    imported_textures = {}
    for asset_path in unreal.EditorAssetLibrary.list_assets(tex_dest_path):
        tex = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(tex, unreal.Texture2D):
            continue
        name_lower = tex.get_name().lower()
        imported_textures[name_lower] = tex

        if "_nor_" in name_lower:
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
            tex.set_editor_property("srgb", False)
            if "_nor_gl_" in name_lower:
                tex.set_editor_property("flip_green_channel", True)
        elif "_disp_" in name_lower:
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_GRAYSCALE)
            tex.set_editor_property("srgb", False)
        elif "_alpha_" in name_lower:
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_ALPHA)
            tex.set_editor_property("srgb", False)
        elif "_arm_" in name_lower:
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property("srgb", False)
        elif any(tok in name_lower for tok in ["_diff_", "_emissive_"]):
            tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_DEFAULT)
            tex.set_editor_property("srgb", True)
            import_data = tex.get_editor_property("asset_import_data")
            source_file = import_data.get_first_filename() if import_data else ""
            if source_file.lower().endswith(".exr"):
                color_settings = tex.get_editor_property("source_color_settings")
                color_settings.set_editor_property(
                    "encoding_override",
                    unreal.TextureSourceEncoding.TSE_S_RGB
                )
                tex.set_editor_property("source_color_settings", color_settings)

    # Group imported textures by their exact prefix
    texture_groups = {}
    for t_name, t_obj in imported_textures.items():
        prefix = get_tex_prefix(t_name)
        texture_groups.setdefault(prefix, {})[t_name] = t_obj

    # Build a Material Instance per Mesh Material Slot
    for asset_path in unreal.EditorAssetLibrary.list_assets(dest_path, recursive=False):
        mesh = unreal.EditorAssetLibrary.load_asset(asset_path)
        if not isinstance(mesh, (unreal.StaticMesh, unreal.SkeletalMesh)):
            continue

        is_static = isinstance(mesh, unreal.StaticMesh)
        slots = list(mesh.static_materials if is_static else mesh.get_editor_property("materials"))
        num_slots = len(slots)

        # Clean slot names (strip Blender/FBX suffixes like ".001" or "_mat")
        clean_slots = []
        for slot in slots:
            s = str(slot.material_slot_name).split(".")[0].lower()
            if s.endswith("_mat"):
                s = s[:-4]
            clean_slots.append(s)

        # Match each slot to its exact texture group without prefix collisions
        # Sort prefixes longest-first so "_glass" matches before the base lamp name
        sorted_prefixes = sorted(texture_groups.keys(), key=len, reverse=True)
        assigned_groups = {}
        unmatched_slots = []

        for idx, s_name in enumerate(clean_slots):
            # Exact match
            if s_name in texture_groups:
                assigned_groups[idx] = (s_name, texture_groups[s_name])
                continue

            # Suffix match (e.g. slot "..._glass" -> prefix "..._glass", base -> base)
            base_slot = min(clean_slots, key=len)
            slot_suffix = s_name[len(base_slot):] if s_name.startswith(base_slot) else ""
            matched_prefix = None
            for p in sorted_prefixes:
                if slot_suffix and p.endswith(slot_suffix):
                    matched_prefix = p
                    break
                elif not slot_suffix and not any(
                    p.endswith(other[len(base_slot):])
                    for other in clean_slots
                    if other != base_slot and other.startswith(base_slot)
                ):
                    matched_prefix = p
                    break

            if matched_prefix:
                assigned_groups[idx] = (matched_prefix, texture_groups[matched_prefix])
            else:
                unmatched_slots.append(idx)

        # Fallback for any remaining unmatched slots: pair remaining groups in order
        used_prefixes = {g[0] for g in assigned_groups.values()}
        remaining_prefixes = [p for p in sorted(texture_groups.keys()) if p not in used_prefixes]
        for idx in unmatched_slots:
            if remaining_prefixes:
                p = remaining_prefixes.pop(0)
                assigned_groups[idx] = (p, texture_groups[p])
            else:
                warn_popup(f"No texture group matched slot '{clean_slots[idx]}'; using all folder textures.")
                assigned_groups[idx] = (clean_slots[idx], imported_textures)

        # Create Material Instances and assign textures
        for idx, (group_name, slot_textures) in assigned_groups.items():
            master_path = choose_master_material(slot_textures.keys())
            master_mat = unreal.EditorAssetLibrary.load_asset(master_path)
            if not master_mat:
                error_popup(f"Master material not found in Content Browser:\n{master_path}")
                return

            if not is_static and isinstance(master_mat, unreal.Material):
                if not master_mat.get_editor_property("used_with_skeletal_mesh"):
                    master_mat.set_editor_property("used_with_skeletal_mesh", True)
                    unreal.MaterialEditingLibrary.recompile_material(master_mat)
                    unreal.EditorAssetLibrary.save_asset(master_path)

            mi_name = f"MI_{folder_name}" if num_slots == 1 else f"MI_{group_name}"
            mi_full_path = f"{dest_path}/{mi_name}"

            if unreal.EditorAssetLibrary.does_asset_exist(mi_full_path):
                mi_asset = unreal.EditorAssetLibrary.load_asset(mi_full_path)
            else:
                mi_factory = unreal.MaterialInstanceConstantFactoryNew()
                mi_asset = asset_tools.create_asset(
                    mi_name, dest_path, unreal.MaterialInstanceConstant, mi_factory
                )

            unreal.MaterialEditingLibrary.set_material_instance_parent(mi_asset, master_mat)

            for tex_name, tex_obj in slot_textures.items():
                for token, param_name in PARAM_MAP.items():
                    if token in tex_name:
                        unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(
                            mi_asset, param_name, tex_obj
                        )
                        break

            # Toggle "Diffuse Texture Used" static switch if present on this Master Material
            has_diffuse = any("_diff_" in t_name for t_name in slot_textures.keys())
            switch_names = unreal.MaterialEditingLibrary.get_static_switch_parameter_names(mi_asset)
            if "Diffuse Texture Used" in switch_names:
                unreal.MaterialEditingLibrary.set_material_instance_static_switch_parameter_value(
                    mi_asset, "Diffuse Texture Used", has_diffuse
                )

            mi_asset.set_editor_property("preview_mesh", unreal.SoftObjectPath(mesh.get_path_name()))
            unreal.MaterialEditingLibrary.update_material_instance(mi_asset)

            if is_static:
                mesh.set_material(idx, mi_asset)
            else:
                mat_slot = slots[idx]
                mat_slot.set_editor_property("material_interface", mi_asset)
                slots[idx] = mat_slot

        if not is_static:
            mesh.set_editor_property("materials", slots)

    for asset_path in unreal.EditorAssetLibrary.list_assets(dest_path, recursive=False):
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if isinstance(asset, unreal.MaterialInterface) and not asset.get_name().startswith("MI_"):
            unreal.EditorAssetLibrary.delete_asset(asset_path)

    unreal.EditorAssetLibrary.save_directory(dest_path, only_if_is_dirty=False)
    unreal.log(f"Successfully imported and configured Poly Haven asset: {folder_name}")


if __name__ == "__main__":
    import_polyhaven_model_folder()
