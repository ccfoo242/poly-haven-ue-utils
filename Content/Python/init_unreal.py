import sys
import traceback
import unreal

__version__ = "dev"

# ==========================================
# Register Import PolyHaven Model Button
# ==========================================
def register_polyhaven_toolbar_button():
    tool_menus = unreal.ToolMenus.get()
    toolbar_menu = tool_menus.extend_menu("LevelEditor.LevelEditorToolBar.PlayToolBar")

    entry = unreal.ToolMenuEntry(
        name="ImportPolyHavenButton",
        type=unreal.MultiBlockType.TOOL_BAR_BUTTON,
        insert_position=unreal.ToolMenuInsert("", unreal.ToolMenuInsertType.DEFAULT)
    )
    entry.set_label("Import PH Model")
    entry.set_tool_tip("Import a Poly Haven model folder and auto-assign materials")
    entry.set_icon("EditorStyle", "ClassIcon.StaticMesh")

    # Reloads the module before running so edits to import_polyhaven_model.py apply immediately
    entry.set_string_command(
        type=unreal.ToolMenuStringCommandType.PYTHON,
        custom_type="",
        string="import importlib, import_polyhaven_model; importlib.reload(import_polyhaven_model); import_polyhaven_model.import_polyhaven_model_folder()"
    )

    toolbar_menu.add_menu_entry("PolyHavenSection", entry)
    tool_menus.refresh_all_widgets()

register_polyhaven_toolbar_button()
unreal.log(f"Poly Haven UE Utils v{__version__} loaded.")
