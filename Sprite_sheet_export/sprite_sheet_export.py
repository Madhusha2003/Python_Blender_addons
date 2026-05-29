bl_info = {
    "name": "Sprite Sheet Exporter",
    "blender": (4, 0, 0),
    "category": "Render",
    "description": "Exports animation sequences as game ready sprite sheets",
    "author": "Madhusha Nirmal",
    "version": (1, 6)
}

import bpy
import os
import shutil

def get_squarest_columns(x):
    if x <= 0:
        return 0
    
    sqrt_val = x ** 0.5
    int_val = int(sqrt_val)
    
    if sqrt_val > int_val:
        return int_val + 1
    return int_val

def stitch_frames_into_sheet(frame_paths, output_path, columns=8):
    if not frame_paths:
        return
    if len(frame_paths) <= 12:
        columns = 4
    elif len(frame_paths) >= 40:
        columns = get_squarest_columns(len(frame_paths))

    # Get individual frame dimensions
    sample_image = bpy.data.images.load(frame_paths[0])
    frame_width, frame_height = sample_image.size
    bpy.data.images.remove(sample_image)

    # Calculate final canvas dimensions
    total_frames = len(frame_paths)
    num_cols = min(columns, total_frames)
    num_rows = (total_frames + num_cols - 1) // num_cols
    canvas_width = frame_width * num_cols
    canvas_height = frame_height * num_rows

    # Initialize flat pixel array for transparent canvas
    canvas = bpy.data.images.new("Sprite_Sheet", width=canvas_width, height=canvas_height, alpha=True)
    canvas_pixels = [0.0] * (canvas_width * canvas_height * 4)

    for frame_index, frame_path in enumerate(frame_paths):
        frame_img = bpy.data.images.load(frame_path)
        frame_pixels = list(frame_img.pixels)
        bpy.data.images.remove(frame_img)

        col = frame_index % num_cols
        # Invert row index because Blender places (0,0) at the bottom-left
        normal_row = frame_index // num_cols
        # 2. Correctly invert it against the grid height so the top row ends up at the canvas ceiling
        row = (num_rows - 1) - normal_row

        cell_x = col * frame_width
        cell_y = row * frame_height

        for y in range(frame_height):
            frame_start = y * frame_width * 4
            canvas_start = ((cell_y + y) * canvas_width + cell_x) * 4
            row_length = frame_width * 4
            
            canvas_pixels[canvas_start : canvas_start + row_length] = \
                frame_pixels[frame_start : frame_start + row_length]

    canvas.pixels = canvas_pixels
    canvas.filepath_raw = output_path
    canvas.file_format = 'PNG'
    canvas.save()
    bpy.data.images.remove(canvas)

class SPRITE_OT_export(bpy.types.Operator):
    bl_idname = "render.sprite_sheet_native"
    bl_label = "Export Sprite Sheet"
    bl_description = "Renders every frame and stitches into a sprite sheet"

    _frames, _paths, _idx, _timer, _temp, _out, _orig = [], [], 0, None, "", "", {}

    def invoke(self, context, event):
        scene = context.scene
        base_path = bpy.path.abspath(scene.render.filepath)

        if not base_path or base_path == "//":
            self.report({'ERROR'}, "Please set an Output Path in Render Properties first!")
            return {'CANCELLED'}

        output_dir = base_path if os.path.isdir(base_path) else os.path.dirname(base_path)
        self._temp = os.path.join(output_dir, "temp_frames")
        self._out = os.path.join(output_dir, "sprite_sheet.png")
        os.makedirs(self._temp, exist_ok=True)

        self._frames = list(range(scene.frame_start, scene.frame_end + 1))
        self._paths, self._idx = [], 0

        # Backup settings
        self._orig = {
            'format': scene.render.image_settings.file_format,
            'color': scene.render.image_settings.color_mode,
            'path': scene.render.filepath,
        }
        scene.render.image_settings.file_format, scene.render.image_settings.color_mode = 'PNG', 'RGBA'

        # Start modal timer loop
        self._timer = context.window_manager.event_timer_add(0.01, window=context.window)
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type != 'TIMER':
            return {'PASS_THROUGH'}

        scene = context.scene

        # Process frames sequentially
        if self._idx < len(self._frames):
            frame = self._frames[self._idx]
            scene.frame_set(frame)

            path = os.path.join(self._temp, f"frame_{frame:04d}.png")
            scene.render.filepath = path
            bpy.ops.render.render(write_still=True)
            self._paths.append(path)
            self._idx += 1
            return {'RUNNING_MODAL'}

        # Restore original settings
        scene.render.image_settings.file_format = self._orig['format']
        scene.render.image_settings.color_mode = self._orig['color']
        scene.render.filepath = self._orig['path']

        try:
            stitch_frames_into_sheet(self._paths, self._out, columns=8)
            shutil.rmtree(self._temp)
            self.report({'INFO'}, f"Saved to: {self._out}")
        except Exception as e:
            self.report({'ERROR'}, f"Stitch failed: {e}")

        context.window_manager.event_timer_remove(self._timer)
        return {'FINISHED'}

    def cancel(self, context):
        scene = context.scene
        scene.render.image_settings.file_format = self._orig.get('format', 'PNG')
        scene.render.image_settings.color_mode = self._orig.get('color', 'RGBA')
        scene.render.filepath = self._orig.get('path', '')
        context.window_manager.event_timer_remove(self._timer)

class SPRITE_OT_confirm(bpy.types.Operator):
    bl_idname      = "render.sprite_sheet_confirm"
    bl_label       = "Export Sprite Sheet"
    bl_description = "Renders every frame and stitches into a sprite sheet"

    def invoke(self, context, event):
        # shows OK btn and wait
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        bpy.ops.render.sprite_sheet_native('INVOKE_DEFAULT')
        return {'FINISHED'}

class SPRITE_PT_panel(bpy.types.Panel):
    bl_label = "Sprite Sheet Exporter"
    bl_idname = "SPRITE_PT_panel_native"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Sprite Export'

    def draw(self, context):
        self.layout.operator("render.sprite_sheet_confirm", icon='RENDER_ANIMATION')

def add_render_menu_button(self, context):
    self.layout.separator()
    self.layout.operator("render.sprite_sheet_confirm", icon='IMAGE_DATA')

classes = (SPRITE_OT_export, SPRITE_OT_confirm, SPRITE_PT_panel)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.TOPBAR_MT_render.append(add_render_menu_button)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)
    bpy.types.TOPBAR_MT_render.remove(add_render_menu_button)

if __name__ == "__main__":
    register()
