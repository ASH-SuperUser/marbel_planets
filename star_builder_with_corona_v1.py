import bpy
import math

# =========================================================
# SETTINGS
# =========================================================

SUBDIVISIONS_SPHERE = 6

STAR_SCALE_RADIUS = 1
# currently not in use [future use possible]
STAR_RADIUS = 806000            # km
STAR_TEMPERATURE = 6500         # Kelvin
STAR_ABSOLUTE_MAGNITUDE = 4.83  # stars absolute magnitude [used to calculate brightness [near max]]

STAR_USE_BRIGHTNESS = None      # int or None, if int then will use that instead of linear equation

CORONA = True                   # bool for corona building
SUBDIVISIONS_CORONA_SPHERE = 12

# =========================================================
# HELPERS
# =========================================================

def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def kelvin_to_rgb(temp_k):
    T = max(1000.0, min(temp_k, 40000.0)) / 100.0

    # ----------------------------
    # Red
    # ----------------------------
    if T <= 66:
        r = 255
    else:
        r = 329.698727446 * ((T - 60) ** -0.1332047592)

    # ----------------------------
    # Green
    # ----------------------------
    if T <= 66:
        g = 99.4708025861 * math.log(T) - 161.1195681661
    else:
        g = 288.1221695283 * ((T - 60) ** -0.0755148492)

    # ----------------------------
    # Blue
    # ----------------------------
    if T >= 66:
        b = 255
    elif T <= 19:
        b = 0
    else:
        b = 138.5177312231 * math.log(T - 10) - 305.0447927307

    # clamp
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))

    # normalize
    return (r / 255.0, g / 255.0, b / 255.0)

# =========================================================
# DELETE OLD SELECTED OBJECTS (OPTIONAL)
# =========================================================

# bpy.ops.object.select_all(action='SELECT')
# bpy.ops.object.delete()


# =========================================================
# CREATE STAR SPHERE
# =========================================================

bpy.ops.mesh.primitive_ico_sphere_add(
    subdivisions=SUBDIVISIONS_SPHERE,
    radius=STAR_SCALE_RADIUS
)

obj = bpy.context.active_object

obj.name = (
    f"STAR_{STAR_RADIUS}_"
    f"{STAR_TEMPERATURE}_"
    f"{int(STAR_ABSOLUTE_MAGNITUDE * 1000)}"
)


# =========================================================
# MATERIAL
# =========================================================

mat = bpy.data.materials.new(
    name=f"StarMaterial_{obj.name}"
)

mat.use_nodes = True

nodes = mat.node_tree.nodes
links = mat.node_tree.links

nodes.clear()


# =========================================================
# NODES
# =========================================================

tex_coord = nodes.new("ShaderNodeTexCoord")
mapping = nodes.new("ShaderNodeMapping")

noise1_base = nodes.new("ShaderNodeTexNoise")
noise2_dark_patch = nodes.new("ShaderNodeTexNoise")
noise3_sunspot = nodes.new("ShaderNodeTexNoise")

layerweight1 = nodes.new("ShaderNodeLayerWeight")

ramp1_base_color = nodes.new("ShaderNodeValToRGB")
ramp2_base_bw = nodes.new("ShaderNodeValToRGB")
ramp3_dark_bw = nodes.new("ShaderNodeValToRGB")
ramp4_sunspot_bw = nodes.new("ShaderNodeValToRGB")
ramp5_brightspot_bw = nodes.new("ShaderNodeValToRGB")
ramp6_layerweight_color = nodes.new("ShaderNodeValToRGB")
ramp7_layerweight_bw = nodes.new("ShaderNodeValToRGB")

mult1_color = nodes.new("ShaderNodeVectorMath")
mult1_color.operation = 'MULTIPLY'

color_add1_color = nodes.new("ShaderNodeMixRGB")
color_add1_color.blend_type = 'ADD'

mult2_es = nodes.new("ShaderNodeVectorMath")
mult2_es.operation = 'MULTIPLY'

mult3_es = nodes.new("ShaderNodeVectorMath")
mult3_es.operation = 'MULTIPLY'

add1_es = nodes.new("ShaderNodeVectorMath")
add1_es.operation = 'ADD'

add2_es = nodes.new("ShaderNodeVectorMath")
add2_es.operation = 'ADD'

mult_bright_spot = nodes.new("ShaderNodeMath")
mult_bright_spot.operation = 'MULTIPLY'

mult_es = nodes.new("ShaderNodeMath")
mult_es.operation = 'MULTIPLY'

principled = nodes.new("ShaderNodeBsdfPrincipled")
output = nodes.new("ShaderNodeOutputMaterial")


# =========================================================
# NODE SETTINGS
# =========================================================

# noise nodes

noise1_base.inputs["Scale"].default_value = 35
noise1_base.inputs["Detail"].default_value = 3.0
noise1_base.inputs["Roughness"].default_value = 0.06
noise1_base.inputs["Lacunarity"].default_value = 11.0
noise1_base.inputs["Distortion"].default_value = 4.0

noise2_dark_patch.inputs["Scale"].default_value = 5
noise2_dark_patch.inputs["Detail"].default_value = 1
noise2_dark_patch.inputs["Roughness"].default_value = 0
noise2_dark_patch.inputs["Lacunarity"].default_value = 0
noise2_dark_patch.inputs["Distortion"].default_value = 0

noise3_sunspot.inputs["Scale"].default_value = 10
noise3_sunspot.inputs["Detail"].default_value = 0
noise3_sunspot.inputs["Roughness"].default_value = 0
noise3_sunspot.inputs["Lacunarity"].default_value = 15
noise3_sunspot.inputs["Distortion"].default_value = 0.2

# color ramp nodes

# Star color
rgb = kelvin_to_rgb(STAR_TEMPERATURE)
rgba = (*rgb, 1.0)

ramp1_base_color.color_ramp.elements[0].position = 0.0
ramp1_base_color.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp1_base_color.color_ramp.elements[1].position = 1.0
ramp1_base_color.color_ramp.elements[1].color = rgba

ramp2_base_bw.color_ramp.elements[0].position = 0.0
ramp2_base_bw.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp2_base_bw.color_ramp.elements[1].position = 1.0
ramp2_base_bw.color_ramp.elements[1].color = (1, 1, 1, 1)

ramp3_dark_bw.color_ramp.elements[0].position = 0.0
ramp3_dark_bw.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp3_dark_bw.color_ramp.elements[1].position = 1.0
ramp3_dark_bw.color_ramp.elements[1].color = (1, 1, 1, 1)

ramp4_sunspot_bw.color_ramp.elements[0].position = 0.120
ramp4_sunspot_bw.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp4_sunspot_bw.color_ramp.elements[1].position = 0.255
ramp4_sunspot_bw.color_ramp.elements[1].color = (1, 1, 1, 1)

ramp5_brightspot_bw.color_ramp.elements[0].position = 0.780
ramp5_brightspot_bw.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp5_brightspot_bw.color_ramp.elements[1].position = 1.0
ramp5_brightspot_bw.color_ramp.elements[1].color = (1, 1, 1, 1)

ramp6_layerweight_color.color_ramp.elements[0].position = 0.164
ramp6_layerweight_color.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp6_layerweight_color.color_ramp.elements[1].position = 0.538
ramp6_layerweight_color.color_ramp.elements[1].color = rgba

ramp7_layerweight_bw.color_ramp.elements[0].position = 0.164
ramp7_layerweight_bw.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp7_layerweight_bw.color_ramp.elements[1].position = 0.538
ramp7_layerweight_bw.color_ramp.elements[1].color = (1, 1, 1, 1)

# layer weight node

layerweight1.inputs["Blend"].default_value = 0.5

# color adder node
color_add1_color.inputs["Fac"].default_value = 1.0
color_add1_color.use_clamp = 1
# color_add1_color.inputs["Clamp"].default_value = 1.0

# multiplication

mult_bright_spot.inputs[1].default_value = 2

# strict : -6.6x + 134          | 4.83 mag -> ~102.1
# lean : -1.8919x + 39.138      | 4.83 mag -> ~30
if isinstance(STAR_USE_BRIGHTNESS, int) and STAR_USE_BRIGHTNESS >= 0:
    emission_strength_multiplier = STAR_USE_BRIGHTNESS
else:
    emission_strength_multiplier = abs(-1.8919*STAR_ABSOLUTE_MAGNITUDE + 39.138)
mult_es.inputs[1].default_value = emission_strength_multiplier            # default : 30

# material

principled.inputs["Metallic"].default_value = 0.0
principled.inputs["Roughness"].default_value = 1.0


# =========================================================
# LINKS
# =========================================================

# [pre noise]

links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

links.new(mapping.outputs["Vector"], noise1_base.inputs["Vector"])
links.new(mapping.outputs["Vector"], noise2_dark_patch.inputs["Vector"])
links.new(mapping.outputs["Vector"], noise3_sunspot.inputs["Vector"])


# [post noise]

links.new(noise1_base.outputs["Fac"], ramp1_base_color.inputs["Fac"])
links.new(noise1_base.outputs["Fac"], ramp2_base_bw.inputs["Fac"])

links.new(noise2_dark_patch.outputs["Fac"], ramp3_dark_bw.inputs["Fac"])

links.new(noise3_sunspot.outputs["Fac"], ramp4_sunspot_bw.inputs["Fac"])
links.new(noise3_sunspot.outputs["Fac"], ramp5_brightspot_bw.inputs["Fac"])

links.new(layerweight1.outputs["Fresnel"], ramp6_layerweight_color.inputs["Fac"])
links.new(layerweight1.outputs["Fresnel"], ramp7_layerweight_bw.inputs["Fac"])

# [post ramp]

links.new(ramp1_base_color.outputs["Color"], mult1_color.inputs[0])

links.new(ramp2_base_bw.outputs["Color"], mult2_es.inputs[0])
links.new(ramp3_dark_bw.outputs["Color"], mult2_es.inputs[1])

links.new(ramp4_sunspot_bw.outputs["Color"], mult3_es.inputs[1])
links.new(ramp4_sunspot_bw.outputs["Color"], mult1_color.inputs[1])

links.new(ramp5_brightspot_bw.outputs["Color"], mult_bright_spot.inputs[0])

links.new(ramp6_layerweight_color.outputs["Color"], color_add1_color.inputs[1])
links.new(mult1_color.outputs["Vector"], color_add1_color.inputs[2])
# [post mult]

links.new(color_add1_color.outputs["Color"], principled.inputs["Base Color"])
links.new(color_add1_color.outputs["Color"], principled.inputs["Emission Color"])
links.new(mult2_es.outputs["Vector"], mult3_es.inputs[0])
links.new(mult3_es.outputs["Vector"], add1_es.inputs[0])
links.new(mult_bright_spot.outputs["Value"], add1_es.inputs[1])
links.new(ramp7_layerweight_bw.outputs["Color"], add2_es.inputs[0])
links.new(add1_es.outputs["Vector"], add2_es.inputs[1])
links.new(add2_es.outputs["Vector"], mult_es.inputs[0])
links.new(mult_es.outputs["Value"], principled.inputs["Emission Strength"])

# [post material]
links.new(principled.outputs["BSDF"], output.inputs["Surface"])


# =========================================================
# NODE POSITIONS
# =========================================================

tex_coord.location = (-1600, 300)
mapping.location = (-1350, 300)

noise1_base.location = (-1100, 650)
noise2_dark_patch.location = (-1100, 300)
noise3_sunspot.location = (-1100, -50)

layerweight1.location = (-1100, -500)

ramp1_base_color.location = (-750, 700)
ramp2_base_bw.location = (-750, 450)
ramp3_dark_bw.location = (-750, 200)

ramp4_sunspot_bw.location = (-750, -100)
ramp5_brightspot_bw.location = (-750, -350)

ramp6_layerweight_color.location = (-750, -700)
ramp7_layerweight_bw.location = (-750, -950)

mult1_color.location = (-350, 550)

mult2_es.location = (-350, 250)
mult3_es.location = (0, 0)

mult_bright_spot.location = (-350, -350)

color_add1_color.location = (0, 500)

add1_es.location = (350, 0)
add2_es.location = (650, -200)

mult_es.location = (950, -200)

principled.location = (1250, 250)
output.location = (1550, 250)


# =========================================================
# ASSIGN MATERIAL
# =========================================================

obj.data.materials.clear()
obj.data.materials.append(mat)

print("Star created successfully.")



# =========================================================
# CORONA
# =========================================================


if CORONA:  

    # -------------------------
    # 1. Create ICO Sphere
    # -------------------------
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions = int(SUBDIVISIONS_CORONA_SPHERE/2),
        radius = STAR_SCALE_RADIUS
    )

    obj = bpy.context.active_object

    obj.name = (
        f"STAR_CORONA_{STAR_RADIUS}_"
        f"{STAR_TEMPERATURE}_"
        f"{int(STAR_ABSOLUTE_MAGNITUDE * 1000)}"
    )

    # -------------------------
    # 2. Add Displace Modifier
    # -------------------------
    disp = obj.modifiers.new(name="Displace", type='DISPLACE')
    disp.mid_level = 0.5
    disp.strength = 0.150

    # Create CLOUD texture
    tex = bpy.data.textures.new("CloudTex", type='CLOUDS')
    tex.noise_scale = 0.15
    tex.noise_depth = 1
    tex.nabla = 0.10

    # Assign texture to displace modifier
    disp.texture = tex

    # -------------------------
    # 3. Subdivision Surface Modifier
    # -------------------------
    subd = obj.modifiers.new(name="Subdivision", type='SUBSURF')
    subd.levels = 2
    subd.render_levels = 2

    # -------------------------
    # 4. Material with Nodes
    # -------------------------
    mat = bpy.data.materials.new(name=f"CoronaMaterial_{obj.name}")

    mat.use_nodes = True

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    nodes.clear()

    # =========================================================
    # NODES
    # =========================================================

    tex_coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")

    noise1_base = nodes.new("ShaderNodeTexNoise")

    ramp1_noise_ramp = nodes.new("ShaderNodeValToRGB")

    mult1_es = nodes.new("ShaderNodeMath")
    mult1_es.operation = 'MULTIPLY'

    principled = nodes.new("ShaderNodeBsdfPrincipled")
    output = nodes.new("ShaderNodeOutputMaterial")


    # =========================================================
    # NODE SETTINGS
    # =========================================================

    rgba = (1, 1, 1, 1.0)
    emission_strength_multiplier = int(emission_strength_multiplier * 0.75)

    # material

    noise1_base.inputs["Scale"].default_value = 5
    noise1_base.inputs["Detail"].default_value = 2.0
    noise1_base.inputs["Roughness"].default_value = 0.7
    noise1_base.inputs["Lacunarity"].default_value = 5.0
    noise1_base.inputs["Distortion"].default_value = 0.0

    ramp1_noise_ramp.color_ramp.elements[0].position = 0.5
    ramp1_noise_ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp1_noise_ramp.color_ramp.elements[1].position = 0.75
    ramp1_noise_ramp.color_ramp.elements[1].color = (1, 1, 1, 0)

    mult1_es.inputs[1].default_value = emission_strength_multiplier

    principled.inputs["Base Color"].default_value = rgba
    principled.inputs["Emission Color"].default_value = rgba
    principled.inputs["Metallic"].default_value = 0.0
    principled.inputs["Roughness"].default_value = 1.0


    # =========================================================
    # LINKS
    # =========================================================

    # [pre noise]

    links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    links.new(mapping.outputs["Vector"], noise1_base.inputs["Vector"])

    links.new(noise1_base.outputs["Fac"], ramp1_noise_ramp.inputs["Fac"])

    links.new(ramp1_noise_ramp.outputs["Color"], mult1_es.inputs[0])

    links.new(mult1_es.outputs["Value"], principled.inputs["Emission Strength"])

    links.new(ramp1_noise_ramp.outputs["Color"], principled.inputs["Alpha"])

    links.new(principled.outputs["BSDF"], output.inputs["Surface"])


    # =========================================================
    # ASSIGN MATERIAL
    # =========================================================

    obj.data.materials.clear()
    obj.data.materials.append(mat)
    print("Corona created successfully")
