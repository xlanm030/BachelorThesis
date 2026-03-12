bl_info = {
    "name": "Random Mushroom Generator",
    "author": "Marie Langová",
    "version": (1, 7),
    "blender": (4, 5, 3),
    "location": "View3D > Sidebar > Mushroom",
    "description": "Blender add-on for generating mushrooms",
    "category": "Object",
}

import bpy
import random
import os
import math
import time
from mathutils import Vector
from bpy.props import FloatProperty, FloatVectorProperty, IntProperty, BoolProperty, StringProperty, EnumProperty, CollectionProperty
from bpy.types import Operator, PropertyGroup

# Available color palettes
COLOR_PALETTES = {
    'NATURAL': {
        'name': 'Natural/Realistic',
        'head': [(0.55, 0.27, 0.07, 1.0), (0.8, 0.2, 0.2, 1.0), (0.9, 0.6, 0.3, 1.0), (0.7, 0.5, 0.3, 1.0), (0.4, 0.2, 0.1, 1.0)],
        'leg': [(0.95, 0.95, 0.9, 1.0), (0.9, 0.85, 0.75, 1.0), (0.85, 0.8, 0.7, 1.0)],
        'ring': [(0.98, 0.98, 0.95, 1.0), (0.92, 0.88, 0.8, 1.0)]
    },
    'RAINBOW': {
        'name': 'Rainbow',
        'head': [(1.0, 0.0, 0.0, 1.0), (1.0, 0.5, 0.0, 1.0), (1.0, 1.0, 0.0, 1.0), (0.0, 1.0, 0.0, 1.0), (0.0, 0.5, 1.0, 1.0), (0.5, 0.0, 1.0, 1.0), (1.0, 0.0, 0.5, 1.0)],
        'leg': [(1.0, 0.9, 0.0, 1.0), (0.9, 1.0, 0.0, 1.0), (0.0, 1.0, 0.9, 1.0), (1.0, 0.7, 0.9, 1.0)],
        'ring': [(1.0, 1.0, 1.0, 1.0), (1.0, 0.95, 0.0, 1.0), (1.0, 0.0, 1.0, 1.0)]
    },
    'FAIRY': {
        'name': 'Fairy Tale',
        'head': [(0.9, 0.1, 0.3, 1.0), (0.6, 0.2, 0.8, 1.0), (0.2, 0.6, 0.9, 1.0), (1.0, 0.4, 0.7, 1.0), (0.4, 0.8, 0.3, 1.0)],
        'leg': [(0.95, 0.95, 1.0, 1.0), (1.0, 0.95, 0.85, 1.0), (0.9, 0.85, 0.95, 1.0)],
        'ring': [(1.0, 1.0, 1.0, 1.0), (1.0, 0.9, 0.95, 1.0)]
    },
    'DARK': {
        'name': 'Dark/Gothic',
        'head': [(0.2, 0.1, 0.15, 1.0), (0.15, 0.1, 0.1, 1.0), (0.3, 0.1, 0.1, 1.0), (0.1, 0.15, 0.2, 1.0), (0.2, 0.15, 0.1, 1.0)],
        'leg': [(0.3, 0.3, 0.3, 1.0), (0.25, 0.2, 0.2, 1.0), (0.2, 0.25, 0.2, 1.0)],
        'ring': [(0.4, 0.4, 0.4, 1.0), (0.35, 0.3, 0.35, 1.0)]
    },
    'PASTEL': {
        'name': 'Pastel',
        'head': [(1.0, 0.8, 0.8, 1.0), (0.8, 0.9, 1.0, 1.0), (0.9, 0.8, 1.0, 1.0), (1.0, 1.0, 0.8, 1.0), (0.8, 1.0, 0.9, 1.0)],
        'leg': [(0.95, 0.95, 1.0, 1.0), (1.0, 0.95, 0.95, 1.0), (0.95, 1.0, 0.95, 1.0)],
        'ring': [(1.0, 1.0, 1.0, 1.0), (0.98, 0.95, 1.0, 1.0)]
    },
    'CUSTOM': {'name': 'Custom', 'head': [], 'leg': [], 'ring': []}
}

# Select custom color
class CustomColorItem(PropertyGroup):
    color: FloatVectorProperty(name="Color", subtype='COLOR', size=4, default=(1.0, 1.0, 1.0, 1.0), min=0.0, max=1.0) # type: ignore

# User-configurable properties
class MushroomGeneratorProperties(PropertyGroup):
    parts_filepath: StringProperty(name="Parts File", description="Path to blender_mushrooms.blend", default="", subtype='FILE_PATH') # type: ignore
    random_count: BoolProperty(name="Random Count", default=True) # type: ignore
    count_min: IntProperty(name="Count Min", default=10, min=1, max=250) # type: ignore
    count_max: IntProperty(name="Count Max", default=25, min=1, max=250) # type: ignore
    count_fixed: IntProperty(name="Count", default=1, min=1, max=250) # type: ignore
    max_distance: FloatProperty(name="Max Distance", default=250.0, min=10, max=1000.0) # type: ignore
    head_scale_min: FloatProperty(name="Head Scale Min", default=1, min=0.5, max=10.0) # type: ignore
    head_scale_max: FloatProperty(name="Head Scale Max", default=1.5, min=0.5, max=10.0) # type: ignore
    leg_height_min: FloatProperty(name="Leg Height Min", default=1, min=1, max=10) # type: ignore
    leg_height_max: FloatProperty(name="Leg Height Max", default=5, min=1, max=10) # type: ignore
    leg_width_min: FloatProperty(name="Leg Width Min", default=2, min=1, max=10) # type: ignore
    leg_width_max: FloatProperty(name="Leg Width Max", default=5, min=1, max=10) # type: ignore
    enable_rings: BoolProperty(name="Enable Rings", default=True) # type: ignore
    ring_probability: FloatProperty(name="Ring Probability (%)", default=20.0, min=0.0, max=100.0) # type: ignore
    color_palette: EnumProperty(
        name="Color Palette",
        items=[('NATURAL', 'Natural', ''), ('RAINBOW', 'Rainbow', ''), ('FAIRY', 'Fairy Tale', ''),
               ('DARK', 'Dark', ''), ('PASTEL', 'Pastel', ''), ('CUSTOM', 'Custom', ''), ('RANDOM', 'Random', '')],
        default='NATURAL') # type: ignore
    custom_head_colors: CollectionProperty(type=CustomColorItem) # type: ignore
    custom_leg_colors: CollectionProperty(type=CustomColorItem) # type: ignore
    custom_ring_colors: CollectionProperty(type=CustomColorItem) # type: ignore
    max_attempts_per_mushroom: IntProperty(name="Placement Attempts", default=50, min=1, max=100) # type: ignore
    use_seed: BoolProperty(name="Use Seed", default=False, description="Use custom seed for reproducible results") # type: ignore
    seed_value: IntProperty(name="Seed", default=0, min=0, max=999999, description="Seed value for random generation") # type: ignore

# Search the file and returns the found parts of mushrooms
def find_parts(blend_file):
    heads, legs, rings = [], [], []
    try:
        with bpy.data.libraries.load(blend_file, link=False) as (data_from, data_to):
            for name in data_from.objects:
                if name.startswith("Head_"): heads.append(name)
                if name.startswith("Leg_"): legs.append(name)
                if name.startswith("Ring_"): rings.append(name)
    except Exception:
        pass
    return heads, legs, rings

# Load objects into the current scene
def append_object_from_blend(blend_file, object_name):
    try:
        with bpy.data.libraries.load(blend_file, link=False) as (data_from, data_to):
            if object_name in data_from.objects:
                data_to.objects = [object_name]
            else:
                return None
        if data_to.objects and data_to.objects[0] is not None:
            obj = data_to.objects[0]
            bpy.context.collection.objects.link(obj)
            return obj
    except Exception as e:
        print("Append error:", e)
    return None

# Make copy of object
def duplicate_object(obj):
    obj_copy = obj.copy()
    if obj.data:
        obj_copy.data = obj.data.copy()
    bpy.context.collection.objects.link(obj_copy)
    return obj_copy

# Check the mushroom material
def ensure_material(obj):
    if not obj.data:
        return None
    if not obj.data.materials:
        mat = bpy.data.materials.new(name=f"{obj.name}_Material")
        mat.use_nodes = True
        obj.data.materials.append(mat)
        return mat
    else:
        mat = obj.data.materials[0]
        if not mat.use_nodes:
            mat.use_nodes = True
        return mat

# Set color
def set_base_color(mat, rgba):
    nodes = mat.node_tree.nodes
    principled = None
    for n in nodes:
        if n.type == 'BSDF_PRINCIPLED':
            principled = n
            break
    if not principled:
        principled = nodes.new(type='ShaderNodeBsdfPrincipled')
        output = nodes.get('Material Output')
        if output:
            mat.node_tree.links.new(principled.outputs[0], output.inputs[0])
    principled.inputs['Base Color'].default_value = rgba

# Calculate radius of mushroom head from bouding box
def get_world_bounds_radius(obj):
    bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    xs = [v.x for v in bbox]
    ys = [v.y for v in bbox]
    center = Vector((sum(xs)/8.0, sum(ys)/8.0, 0.0))
    max_r = 0.0
    for v in bbox:
        r = (Vector((v.x, v.y, 0.0)) - center).length
        if r > max_r:
            max_r = r
    return max_r

# Select a random color from palletes or generates a completly new one
def get_color_from_palette(props, part_type):
    palette_key = props.color_palette
    
    if palette_key == 'RANDOM':
        return (random.random(), random.random(), random.random(), 1.0)
    
    if palette_key == 'CUSTOM':
        colors_prop = {'head': props.custom_head_colors, 'leg': props.custom_leg_colors, 'ring': props.custom_ring_colors}
        colors = colors_prop.get(part_type, [])
        if len(colors) > 0:
            return tuple(random.choice(colors).color)
        return (random.random(), random.random(), random.random(), 1.0)
    
    palette = COLOR_PALETTES.get(palette_key, COLOR_PALETTES['NATURAL'])
    colors = palette.get(part_type, [])
    return random.choice(colors) if colors else (random.random(), random.random(), random.random(), 1.0)

# Return the origin back to the top
def set_origin_to_top(obj):
    if obj.type != 'MESH' or not obj.data:
        return
    
    mesh = obj.data
    if len(mesh.vertices) == 0:
        return
    
    max_z = max(v.co.z for v in mesh.vertices)
    xs = [v.co.x for v in mesh.vertices]
    ys = [v.co.y for v in mesh.vertices]
    center_x = sum(xs) / len(xs)
    center_y = sum(ys) / len(ys)
    
    offset = Vector((-center_x, -center_y, -max_z))
    for v in mesh.vertices:
        v.co += offset
    
    mesh.update()

# Find center of leg using mesh geometry
def find_leg_center_at_height(leg_obj, target_z, leg_height):
    if leg_obj.type != 'MESH' or not leg_obj.data:
        return leg_obj.location.x, leg_obj.location.y, 1.0
    
    mesh = leg_obj.data
    mat = leg_obj.matrix_world
    tolerance = leg_height * 0.05
    vertices_at_height = []
    
    for vert in mesh.vertices:
        v_world = mat @ vert.co
        if abs(v_world.z - target_z) < tolerance:
            vertices_at_height.append(v_world)
    
    if len(vertices_at_height) >= 3:
        center_x = sum(v.x for v in vertices_at_height) / len(vertices_at_height)
        center_y = sum(v.y for v in vertices_at_height) / len(vertices_at_height)
        distances = [math.sqrt((v.x - center_x)**2 + (v.y - center_y)**2) for v in vertices_at_height]
        radius = max(distances) if distances else 1.0
        return center_x, center_y, radius
    else:
        return leg_obj.location.x, leg_obj.location.y, 1.0

# Calculate ring width and heidht using bounding box
def calculate_ring_dimensions(ring_obj):
    ring_bbox = ring_obj.bound_box
    ring_xs_local = [v[0] for v in ring_bbox]
    ring_ys_local = [v[1] for v in ring_bbox]
    ring_zs_local = [v[2] for v in ring_bbox]
    
    ring_original_width = max(max(ring_xs_local) - min(ring_xs_local), max(ring_ys_local) - min(ring_ys_local))
    ring_original_height = max(ring_zs_local) - min(ring_zs_local)
    
    return ring_original_width, ring_original_height

# Change ring width based on leg width
def calculate_ring_target_width(leg_width_at_bottom):
    min_extra_width = max(leg_width_at_bottom * 0.7, 3.0)
    max_extra_width = max(leg_width_at_bottom * 1.2, 5.0)
    return leg_width_at_bottom + random.uniform(min_extra_width, max_extra_width)

# Calculate the correct tilt for the ring
def calculate_ring_rotation(center_x, center_y, center_x_bottom, center_y_bottom, ring_scaled_height):
    direction_x = center_x_bottom - center_x
    direction_y = center_y_bottom - center_y
    
    if ring_scaled_height > 0.001:
        horizontal_dist = math.sqrt(direction_x**2 + direction_y**2)
        if horizontal_dist > 0.001:
            tilt_angle = math.atan2(horizontal_dist, ring_scaled_height)
            tilt_direction = math.atan2(direction_y, direction_x)
            angle_y = math.sin(tilt_direction) * tilt_angle
            angle_x = -math.cos(tilt_direction) * tilt_angle
            return angle_x, angle_y
    
    return 0.0, 0.0

# Change tilt for the ring
def position_ring_on_leg(ring_obj, center_x, center_y, target_ring_z, angle_x, angle_y):
    ring_obj.rotation_euler[0] = angle_x
    ring_obj.rotation_euler[1] = angle_y
    ring_obj.rotation_euler[2] = 0
    
    ring_obj.location.x = center_x
    ring_obj.location.y = center_y
    ring_obj.location.z = target_ring_z
    
    bpy.context.view_layer.update()
    
    ring_origin_world = ring_obj.matrix_world.translation
    offset_x = center_x - ring_origin_world.x
    offset_y = center_y - ring_origin_world.y
    
    ring_obj.location.x += offset_x
    ring_obj.location.y += offset_y

# Calculate dimensions af leg using bounding box
def get_leg_bbox_info(leg_obj):
    mat = leg_obj.matrix_world
    leg_bbox_world = [mat @ Vector(c) for c in leg_obj.bound_box]
    leg_zs = [v.z for v in leg_bbox_world]
    leg_top_z = max(leg_zs)
    leg_bottom_z = min(leg_zs)
    leg_height = leg_top_z - leg_bottom_z
    return leg_top_z, leg_bottom_z, leg_height

# Create copy of ring with right properties
def create_and_setup_ring(ring_src, leg_obj, head_scale):
    ring_obj = duplicate_object(ring_src)
    
    # Apply  scale
    ring_obj.scale = (1.0, 1.0, head_scale)
    bpy.context.view_layer.update()
    
    # Set origin to top
    set_origin_to_top(ring_obj)
    bpy.context.view_layer.update()
    
    return ring_obj

# Generate ring with all properties
def generate_ring_for_mushroom(ring_src, leg_obj, head_scale, ring_color):
    # Create and setup ring
    ring_obj = create_and_setup_ring(ring_src, leg_obj, head_scale)
    
    # Get leg dimensions
    leg_top_z, leg_bottom_z, leg_height = get_leg_bbox_info(leg_obj)
    
    # Calculate ring position
    height_percent = 0.25
    target_ring_z = leg_top_z - (height_percent * leg_height)
    
    # Find leg center at right height
    center_x, center_y, leg_radius_at_height = find_leg_center_at_height(leg_obj, target_ring_z, leg_height)
    leg_width_at_height = leg_radius_at_height * 2.0
    
    # Get ring dimensions
    ring_original_width, ring_original_height = calculate_ring_dimensions(ring_obj)
    
    # Calculate ring scaled height
    ring_scaled_height = max(leg_height * 0.1, 0.2)
    
    # Calculate bottom ring position
    bottom_ring_z = target_ring_z - ring_scaled_height
    
    # Find leg center at bottom ring end
    center_x_bottom, center_y_bottom, leg_radius_at_bottom = find_leg_center_at_height(leg_obj, bottom_ring_z, leg_height)
    leg_width_at_bottom = leg_radius_at_bottom * 2.0
    
    # Calculate ring width
    target_ring_width = calculate_ring_target_width(leg_width_at_bottom)
    
    # Apply final scale
    ring_width_scale = target_ring_width / ring_original_width if ring_original_width > 0 else 1.0
    ring_obj.scale = (ring_width_scale, ring_width_scale, ring_scaled_height)
    
    # Calculate rotation
    angle_x, angle_y = calculate_ring_rotation(center_x, center_y, center_x_bottom, center_y_bottom, ring_scaled_height)
    
    # Position ring
    position_ring_on_leg(ring_obj, center_x, center_y, target_ring_z, angle_x, angle_y)
    
    # Apply color
    m = ensure_material(ring_obj)
    if m:
        set_base_color(m, ring_color)
    
    return ring_obj

# Position leg and head to scene
def position_mushroom_parts(leg_obj, head_obj, pos2):
    bpy.context.view_layer.update()
    leg_bbox_world = [leg_obj.matrix_world @ Vector(c) for c in leg_obj.bound_box]
    
    leg_obj.location.x = pos2.x
    leg_obj.location.y = pos2.y
    leg_obj.location.z = max(v.z for v in leg_bbox_world) - min(v.z for v in leg_bbox_world)
    
    bpy.context.view_layer.update()
    
    head_obj.location.x = leg_obj.location.x
    head_obj.location.y = leg_obj.location.y
    head_obj.location.z = leg_obj.location.z
    
    bpy.context.view_layer.update()

# Check for colisions with between mushroom and existing ones
def check_collision(pos2, head_radius, placed_heads):
    for (p, r_existing) in placed_heads:
        dist = (Vector((p.x, p.y)) - pos2).length
        if dist < (r_existing + head_radius) * 0.98:
            return True
    return False

# Main operator generate mushrooms
class OBJECT_OT_generate_mushroom(Operator):
    bl_idname = "object.generate_mushroom"
    bl_label = "Generate Mushroom(s)"
    bl_description = "Generate random mushrooms with collision avoidance and rings"
    bl_options = {'REGISTER', 'UNDO'}

    # executes all methods
    def execute(self, context):
        start_time = time.time()
        
        props = context.scene.mushroom_generator
        
        # Set seed
        if props.use_seed:
            random.seed(props.seed_value)

        # Find blend file
        blend_file = self.find_blend_file(props)
        if not blend_file:
            self.report({'ERROR'}, "Parts file not found.")
            return {'CANCELLED'}

        # Find parts
        heads, legs, rings = find_parts(blend_file)
        if not heads or not legs:
            self.report({'ERROR'}, "No Head_ or Leg_ objects found.")
            return {'CANCELLED'}
        
        if props.enable_rings and not rings:
            self.report({'WARNING'}, "Rings enabled but no Ring_ objects found.")

        # Determine count
        count = random.randint(props.count_min, props.count_max) if props.random_count else props.count_fixed

        # Generate mushrooms
        created, placed_heads = self.generate_mushrooms(context, props, heads, legs, rings, count, blend_file)

        # Report result of measured time
        total_time = time.time() - start_time
        
        if created == 0:
            self.report({'WARNING'}, "No mushrooms were placed.")
        else:
            print(f"Total time: {total_time:.3f}s")
            self.report({'INFO'}, f"Generated {created} mushroom(s).")

        return {'FINISHED'}

    # Find file containing mushroom parts
    def find_blend_file(self, props):
        current_blend = bpy.data.filepath
        if current_blend:
            blend_dir = os.path.dirname(current_blend)
            candidate = os.path.join(blend_dir, "blender_mushrooms.blend")
            if os.path.exists(candidate):
                return candidate
        
        if props.parts_filepath:
            candidate = bpy.path.abspath(props.parts_filepath)
            if os.path.exists(candidate):
                return candidate
        
        return None

    # Count created mushrooms and total attempts
    def generate_mushrooms(self, context, props, heads, legs, rings, count, blend_file):
        """Generate specified number of mushrooms"""
        placed_heads = []
        center = Vector((0.0, 0.0))
        created = 0
        attempts_total = 0
        max_total_attempts = count * props.max_attempts_per_mushroom
        mushroom_number = 1

        while created < count and attempts_total < max_total_attempts:
            attempts_total += 1
            
            success = self.try_create_mushroom(props, heads, legs, rings, blend_file, center, placed_heads, mushroom_number)
            if success:
                created += 1
                mushroom_number += 1

        return created, placed_heads

    # Create mushroom
    def try_create_mushroom(self, props, heads, legs, rings, blend_file, center, placed_heads, mushroom_number):
        """Attempt to create a single mushroom"""
        # Select random parts
        head_name = random.choice(heads)
        leg_name = random.choice(legs)

        # Load parts
        head_src = self.get_or_load_part(blend_file, head_name)
        leg_src = self.get_or_load_part(blend_file, leg_name)
        
        if not head_src or not leg_src:
            return False

        # Create mushroom
        leg_obj = duplicate_object(leg_src)
        head_obj = duplicate_object(head_src)

        # Scale parts
        zscale = random.uniform(props.leg_height_min, props.leg_height_max)
        xyscale = random.uniform(props.leg_width_min, props.leg_width_max)
        leg_obj.scale = (xyscale, xyscale, zscale)
        head_scale = random.uniform(props.head_scale_min, props.head_scale_max)
        head_obj.scale = (head_scale, head_scale, head_scale)

        # Set random position
        angle = random.random() * 2.0 * math.pi
        r = (random.random() ** 0.5) * props.max_distance
        pos2 = Vector((center.x + math.cos(angle) * r, center.y + math.sin(angle) * r))

        # Position parts
        position_mushroom_parts(leg_obj, head_obj, pos2)
        head_radius = get_world_bounds_radius(head_obj)

        # Check collision
        if check_collision(pos2, head_radius, placed_heads):
            bpy.data.objects.remove(leg_obj, do_unlink=True)
            bpy.data.objects.remove(head_obj, do_unlink=True)
            return False

        # Success - finalize mushroom
        placed_heads.append((pos2.copy(), head_radius))
        
        # Apply colors
        head_color = get_color_from_palette(props, 'head')
        leg_color = get_color_from_palette(props, 'leg')
        ring_color = get_color_from_palette(props, 'ring')
        
        self.apply_material(head_obj, head_color)
        self.apply_material(leg_obj, leg_color)

        # Add ring if needed
        ring_obj = None
        if props.enable_rings and rings and random.random() * 100 < props.ring_probability:
            ring_name = random.choice(rings)
            ring_src = self.get_or_load_part(blend_file, ring_name)
            
            if ring_src:
                ring_obj = generate_ring_for_mushroom(ring_src, leg_obj, head_scale, ring_color)
                ring_obj.parent = leg_obj
                ring_obj.matrix_parent_inverse = leg_obj.matrix_world.inverted()

        # Parent head to leg
        head_obj.parent = leg_obj
        head_obj.matrix_parent_inverse = leg_obj.matrix_world.inverted()

        # Name objects
        leg_obj.name = f"Mushroom_{mushroom_number:03d}"
        head_obj.name = f"Mushroom_{mushroom_number:03d}_Head"
        if ring_obj:
            ring_obj.name = f"Mushroom_{mushroom_number:03d}_Ring"

        return True

    # Get already loaded parts or load them
    def get_or_load_part(self, blend_file, part_name):
        obj = bpy.data.objects.get(part_name)
        if obj is None:
            obj = append_object_from_blend(blend_file, part_name)
            if obj:
                obj.hide_set(True)
                obj.hide_render = True
        return obj

    # Apply material and color
    def apply_material(self, obj, color):
        m = ensure_material(obj)
        if m:
            set_base_color(m, color)

# Operator load parts
class OBJECT_OT_load_mushroom_parts(Operator):
    bl_idname = "object.load_mushroom_parts"
    bl_label = "Scan/Load Parts"
    bl_description = "Scan parts file for Head_, Leg_, and Ring_ objects"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        props = context.scene.mushroom_generator
        
        # Find blend file
        blend_file = self.find_blend_file(props)
        if not blend_file:
            self.report({'ERROR'}, "Parts file not found.")
            return {'CANCELLED'}

        # Find and load parts
        heads, legs, rings = find_parts(blend_file)
        if not heads and not legs and not rings:
            self.report({'WARNING'}, "No parts found.")
            return {'CANCELLED'}

        appended = 0
        for name in heads + legs + rings:
            if name in bpy.data.objects:
                continue
            obj = append_object_from_blend(blend_file, name)
            if obj:
                obj.hide_set(True)
                obj.hide_render = True
                appended += 1

        self.report({'INFO'}, f"Found Heads: {len(heads)}, Legs: {len(legs)}, Rings: {len(rings)}. Appended: {appended}")
        return {'FINISHED'}

    # Finf blend file with mushroom parts
    def find_blend_file(self, props):
        current_blend = bpy.data.filepath
        if current_blend:
            blend_dir = os.path.dirname(current_blend)
            candidate = os.path.join(blend_dir, "blender_mushrooms.blend")
            if os.path.exists(candidate):
                return candidate
        
        if props.parts_filepath:
            candidate = bpy.path.abspath(props.parts_filepath)
            if os.path.exists(candidate):
                return candidate
        
        return None

# Operator set custom color
class OBJECT_OT_add_custom_color(Operator):
    bl_idname = "object.add_custom_color"
    bl_label = "Add Color"
    part_type: StringProperty() # type: ignore
    
    def execute(self, context):
        props = context.scene.mushroom_generator
        if self.part_type == 'head': props.custom_head_colors.add()
        elif self.part_type == 'leg': props.custom_leg_colors.add()
        elif self.part_type == 'ring': props.custom_ring_colors.add()
        return {'FINISHED'}

# Operator remove custom color
class OBJECT_OT_remove_custom_color(Operator):
    bl_idname = "object.remove_custom_color"
    bl_label = "Remove Color"
    part_type: StringProperty() # type: ignore
    index: IntProperty() # type: ignore
    
    def execute(self, context):
        props = context.scene.mushroom_generator
        if self.part_type == 'head' and self.index < len(props.custom_head_colors):
            props.custom_head_colors.remove(self.index)
        elif self.part_type == 'leg' and self.index < len(props.custom_leg_colors):
            props.custom_leg_colors.remove(self.index)
        elif self.part_type == 'ring' and self.index < len(props.custom_ring_colors):
            props.custom_ring_colors.remove(self.index)
        return {'FINISHED'}

# UI Panel
class MushroomGeneratorPanel(bpy.types.Panel):
    bl_label = "Mushroom Generator"
    bl_idname = "PT_MushroomGenerator"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Mushroom'

    def draw(self, context):
        layout = self.layout
        props = context.scene.mushroom_generator

        # Setup
        box = layout.box()
        box.label(text="Setup", icon='FILE_BLEND')
        box.prop(props, "parts_filepath", text="Parts file")
        box.operator("object.load_mushroom_parts", icon='IMPORT')

        # Count & Spread
        layout.separator()
        box = layout.box()
        box.label(text="Count & Spread", icon='DUPLICATE')
        row = box.row(align=True)
        row.prop(props, "random_count")
        if props.random_count:
            box.prop(props, "count_min")
            box.prop(props, "count_max")
        else:
            box.prop(props, "count_fixed")
        box.prop(props, "max_distance")

        # Scale Ranges
        layout.separator()
        box = layout.box()
        box.label(text="Scale Ranges", icon='ARROW_LEFTRIGHT')
        box.prop(props, "head_scale_min")
        box.prop(props, "head_scale_max")
        box.prop(props, "leg_height_min")
        box.prop(props, "leg_height_max")
        box.prop(props, "leg_width_min")
        box.prop(props, "leg_width_max")

        # Ring Settings
        layout.separator()
        box = layout.box()
        box.label(text="Ring Settings", icon='MESH_TORUS')
        box.prop(props, "enable_rings")
        if props.enable_rings:
            box.prop(props, "ring_probability")

        # Color Palette
        layout.separator()
        box = layout.box()
        box.label(text="Color Palette", icon='COLOR')
        box.prop(props, "color_palette", text="")
        
        if props.color_palette == 'CUSTOM':
            self.draw_custom_colors(box, props, "Head Colors:", 'head', props.custom_head_colors, 'MESH_UVSPHERE')
            self.draw_custom_colors(box, props, "Leg Colors:", 'leg', props.custom_leg_colors, 'MESH_CYLINDER')
            if props.enable_rings:
                self.draw_custom_colors(box, props, "Ring Colors:", 'ring', props.custom_ring_colors, 'MESH_TORUS')

        # Seed Settings
        layout.separator()
        box = layout.box()
        box.label(text="Random Seed", icon='MODIFIER')
        box.prop(props, "use_seed")
        if props.use_seed:
            box.prop(props, "seed_value")

        layout.separator()
        layout.operator("object.generate_mushroom", icon='MESH_CYLINDER')

    def draw_custom_colors(self, box, props, label, part_type, colors, icon):
        """Draw custom color UI section"""
        sub_box = box.box()
        sub_box.label(text=label, icon=icon)
        for i, color_item in enumerate(colors):
            row = sub_box.row(align=True)
            row.prop(color_item, "color", text="")
            op = row.operator("object.remove_custom_color", text="", icon='X')
            op.part_type = part_type
            op.index = i
        op = sub_box.operator("object.add_custom_color", text=f"Add {label.split()[0]} Color", icon='ADD')
        op.part_type = part_type

# Registration
classes = (
    CustomColorItem,
    MushroomGeneratorProperties,
    OBJECT_OT_generate_mushroom,
    OBJECT_OT_load_mushroom_parts,
    OBJECT_OT_add_custom_color,
    OBJECT_OT_remove_custom_color,
    MushroomGeneratorPanel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.mushroom_generator = bpy.props.PointerProperty(type=MushroomGeneratorProperties)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.mushroom_generator

if __name__ == "__main__":
    register()
