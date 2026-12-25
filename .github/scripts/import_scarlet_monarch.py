#!/usr/bin/env python3
"""Import the uploaded Scarlet Monarch Blockbench model and texture into Rift Lord."""
from pathlib import Path
import json
import math
from PIL import Image

ROOT = Path(".")
JAVA = ROOT / "src/main/java/com/example/riftlord"
RES = ROOT / "src/main/resources/assets/riftlord"
MODEL_INPUT = ROOT / ".github/scripts/assets/scarlet_monarch.bbmodel"
TEXTURE_INPUT = ROOT / ".github/scripts/assets/scarlet_monarch_texture.png"
GEOMETRY_OUT = RES / "models/armor/blood_monarch_geometry.json"
TEXTURE_OUT = RES / "textures/models/armor/blood_monarch_geometry.png"
JAVA_OUT = JAVA / "BloodMonarchArmorLayer.java"

if not MODEL_INPUT.is_file() or not TEXTURE_INPUT.is_file():
    raise SystemExit("Scarlet Monarch working assets are missing from .github/scripts/assets/.")

model = json.loads(MODEL_INPUT.read_text(encoding="utf-8"))
resolution = model.get("resolution", {})
texture_width = int(resolution.get("width", 0))
texture_height = int(resolution.get("height", 0))
if texture_width <= 0 or texture_height <= 0:
    raise SystemExit("Scarlet Monarch model has no valid texture resolution.")

with Image.open(TEXTURE_INPUT) as image:
    image.verify()
with Image.open(TEXTURE_INPUT) as image:
    if image.size != (texture_width, texture_height):
        raise SystemExit(f"Scarlet Monarch texture is {image.size}, model expects {(texture_width, texture_height)}.")
    image.convert("RGBA").save(TEXTURE_OUT)

element_owner = {}
def collect_group(node, root_name):
    for child in node.get("children", []):
        if isinstance(child, str):
            element_owner[child] = (root_name, node)
        elif isinstance(child, dict):
            collect_group(child, root_name)

for root_group in model.get("outliner", []):
    collect_group(root_group, root_group.get("name", ""))

group_names = {
    ("helmet", "head"): "head",
    ("chestplate", "body"): "body",
    ("chestplate", "rightArm"): "right_arm",
    ("chestplate", "leftArm"): "left_arm",
    ("chestplate", "cape"): "cape",
    ("leggings", "body"): "leggings_body",
    ("leggings", "tabard"): "tabard",
    ("leggings", "rightLeg"): "leggings_right_leg",
    ("leggings", "leftLeg"): "leggings_left_leg",
    ("boots", "rightLeg"): "boots_right_leg",
    ("boots", "leftLeg"): "boots_left_leg",
}
groups = {name: [] for name in group_names.values()}

def rotate(v, rotation):
    """Blockbench Euler rotation in X, then Y, then Z order."""
    x, y, z = v
    rx, ry, rz = [math.radians(float(a)) for a in rotation]
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    y, z = y * cx - z * sx, y * sx + z * cx
    x, z = x * cy + z * sy, -x * sy + z * cy
    x, y = x * cz - y * sz, x * sz + y * cz
    return (x, y, z)

def transform_point(point, group_origin, element_origin, rotation):
    relative = tuple(point[i] - element_origin[i] for i in range(3))
    turned = rotate(relative, rotation)
    blockbench = tuple(element_origin[i] + turned[i] for i in range(3))
    # PlayerModel uses +Y down; Blockbench's free model uses +Y up.
    return [
        round(blockbench[0] - group_origin[0], 5),
        round(group_origin[1] - blockbench[1], 5),
        round(blockbench[2] - group_origin[2], 5),
    ]

def transform_normal(normal, rotation):
    turned = rotate(normal, rotation)
    length = math.sqrt(sum(x * x for x in turned)) or 1.0
    return [round(turned[0] / length, 6),
            round(-turned[1] / length, 6),
            round(turned[2] / length, 6)]

face_defs = {
    "north": (lambda x0,y0,z0,x1,y1,z1: [(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)], (0,0,-1)),
    "south": (lambda x0,y0,z0,x1,y1,z1: [(x1,y1,z1),(x0,y1,z1),(x0,y0,z1),(x1,y0,z1)], (0,0,1)),
    "east":  (lambda x0,y0,z0,x1,y1,z1: [(x1,y1,z0),(x1,y1,z1),(x1,y0,z1),(x1,y0,z0)], (1,0,0)),
    "west":  (lambda x0,y0,z0,x1,y1,z1: [(x0,y1,z1),(x0,y1,z0),(x0,y0,z0),(x0,y0,z1)], (-1,0,0)),
    "up":    (lambda x0,y0,z0,x1,y1,z1: [(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)], (0,1,0)),
    "down":  (lambda x0,y0,z0,x1,y1,z1: [(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)], (0,-1,0)),
}

for element in model.get("elements", []):
    if element.get("type") != "cube":
        raise SystemExit(f"Unsupported Blockbench element type: {element.get('type')} ({element.get('name')})")
    owner = element_owner.get(element.get("uuid"))
    if owner is None:
        raise SystemExit(f"Blockbench element has no parent group: {element.get('name')}")
    root_name, group = owner
    group_key = group_names.get((root_name, group.get("name")))
    if group_key is None:
        raise SystemExit(f"Unexpected Monarch group: {root_name}/{group.get('name')}")
    group_origin = group.get("origin", [0.0, 0.0, 0.0])
    element_origin = element.get("origin", [
        (element["from"][0] + element["to"][0]) * 0.5,
        (element["from"][1] + element["to"][1]) * 0.5,
        (element["from"][2] + element["to"][2]) * 0.5,
    ])
    rotation = element.get("rotation", [0.0, 0.0, 0.0])
    x0, y0, z0 = [float(x) for x in element["from"]]
    x1, y1, z1 = [float(x) for x in element["to"]]
    for face_name, face in element.get("faces", {}).items():
        if face_name not in face_defs:
            raise SystemExit(f"Unexpected face direction {face_name} on {element.get('name')}")
        if face.get("texture") not in (0, None):
            raise SystemExit(f"Unexpected texture index on {element.get('name')}/{face_name}")
        if face.get("rotation", 0) not in (0, None):
            raise SystemExit(f"Rotated face UV is not supported on {element.get('name')}/{face_name}")
        uv = face.get("uv")
        if not uv or len(uv) != 4:
            raise SystemExit(f"Missing UV rectangle on {element.get('name')}/{face_name}")
        corners, normal = face_defs[face_name]
        points = corners(x0,y0,z0,x1,y1,z1)
        u0, v0, u1, v1 = [float(x) for x in uv]
        uv_points = [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        vertices = []
        for point, uv_point in zip(points, uv_points):
            local = transform_point(point, group_origin, element_origin, rotation)
            vertices.append([*local, round(uv_point[0], 4), round(uv_point[1], 4)])
        groups[group_key].append({
            "normal": transform_normal(normal, rotation),
            "vertices": vertices,
        })

missing = [name for name, faces in groups.items() if not faces]
if missing:
    raise SystemExit(f"Scarlet Monarch has empty geometry groups: {missing}")
if not model.get("elements"):
    raise SystemExit("Scarlet Monarch model has no geometry cubes.")

GEOMETRY_OUT.parent.mkdir(parents=True, exist_ok=True)
GEOMETRY_OUT.write_text(json.dumps({
    "textureWidth": texture_width,
    "textureHeight": texture_height,
    "groups": groups,
}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

java_source = r'''package com.example.riftlord;

import com.google.gson.Gson;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.client.player.AbstractClientPlayer;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;

/** 3D Scarlet Monarch armor imported from the user's Blockbench model. */
final class BloodMonarchArmorLayer extends RenderLayer<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> {
    private static final ResourceLocation TEXTURE =
            ResourceLocation.fromNamespaceAndPath(RiftLord.ID, "textures/models/armor/blood_monarch_geometry.png");
    private static final String GEOMETRY_RESOURCE =
            "/assets/riftlord/models/armor/blood_monarch_geometry.json";
    private static final GeometryData GEOMETRY = loadGeometry();

    private static final class GeometryData {
        int textureWidth;
        int textureHeight;
        Map<String, List<FaceData>> groups;
    }

    private static final class FaceData {
        float[] normal;
        float[][] vertices;
    }

    BloodMonarchArmorLayer(RenderLayerParent<AbstractClientPlayer, PlayerModel<AbstractClientPlayer>> parent) {
        super(parent);
    }

    private static GeometryData loadGeometry() {
        try (InputStream stream = BloodMonarchArmorLayer.class.getResourceAsStream(GEOMETRY_RESOURCE)) {
            if (stream == null) throw new IllegalStateException("Missing Scarlet Monarch geometry resource: " + GEOMETRY_RESOURCE);
            GeometryData data = new Gson().fromJson(
                    new InputStreamReader(stream, StandardCharsets.UTF_8), GeometryData.class);
            if (data == null || data.textureWidth <= 0 || data.textureHeight <= 0 || data.groups == null) {
                throw new IllegalStateException("Scarlet Monarch geometry resource is invalid.");
            }
            return data;
        } catch (Exception exception) {
            throw new ExceptionInInitializerError(exception);
        }
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffer, int packedLight,
                       AbstractClientPlayer player, float limbSwing, float limbSwingAmount,
                       float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
        boolean helmet = player.getItemBySlot(EquipmentSlot.HEAD).is(RiftLord.HELMET.get());
        boolean chest = player.getItemBySlot(EquipmentSlot.CHEST).is(RiftLord.ARMOR.get(0).get());
        boolean leggings = player.getItemBySlot(EquipmentSlot.LEGS).is(RiftLord.ARMOR.get(1).get());
        boolean boots = player.getItemBySlot(EquipmentSlot.FEET).is(RiftLord.ARMOR.get(2).get());
        if (!helmet && !chest && !leggings && !boots) return;

        PlayerModel<AbstractClientPlayer> model = getParentModel();
        if (helmet) renderGroup(poseStack, buffer, packedLight, "head", model.head, 0.0F, 0.0F, 0.0F);

        if (chest) {
            renderGroup(poseStack, buffer, packedLight, "body", model.body, 0.0F, 0.0F, 0.0F);
            // Blockbench labels right/left from the opposite X-axis convention to PlayerModel.
            renderGroup(poseStack, buffer, packedLight, "right_arm", model.leftArm, 0.0F, 0.0F, 0.0F);
            renderGroup(poseStack, buffer, packedLight, "left_arm", model.rightArm, 0.0F, 0.0F, 0.0F);
            renderGroup(poseStack, buffer, packedLight, "cape", model.body, 0.0F, 0.0F, 3.0F);
        }

        if (leggings) {
            renderGroup(poseStack, buffer, packedLight, "leggings_body", model.body, 0.0F, 0.0F, 0.0F);
            renderGroup(poseStack, buffer, packedLight, "tabard", model.body, 0.0F, 11.0F, -3.3F);
            renderGroup(poseStack, buffer, packedLight, "leggings_right_leg", model.leftLeg, 0.0F, 0.0F, 0.0F);
            renderGroup(poseStack, buffer, packedLight, "leggings_left_leg", model.rightLeg, 0.0F, 0.0F, 0.0F);
        }

        if (boots) {
            renderGroup(poseStack, buffer, packedLight, "boots_right_leg", model.leftLeg, 0.0F, 0.0F, 0.0F);
            renderGroup(poseStack, buffer, packedLight, "boots_left_leg", model.rightLeg, 0.0F, 0.0F, 0.0F);
        }
    }

    private static void renderGroup(PoseStack poseStack, MultiBufferSource buffer, int packedLight,
                                    String groupName, ModelPart parent,
                                    float offsetX, float offsetY, float offsetZ) {
        List<FaceData> faces = GEOMETRY.groups.get(groupName);
        if (faces == null || faces.isEmpty()) return;

        poseStack.pushPose();
        parent.translateAndRotate(poseStack);
        poseStack.translate(offsetX / 16.0F, offsetY / 16.0F, offsetZ / 16.0F);
        PoseStack.Pose pose = poseStack.last();
        VertexConsumer consumer = buffer.getBuffer(RenderType.entityCutoutNoCull(TEXTURE));

        for (FaceData face : faces) {
            float nx = face.normal[0];
            float ny = face.normal[1];
            float nz = face.normal[2];
            for (float[] vertex : face.vertices) {
                consumer.addVertex(pose.pose(), vertex[0] / 16.0F, vertex[1] / 16.0F, vertex[2] / 16.0F)
                        .setColor(255, 255, 255, 255)
                        .setUv(vertex[3] / GEOMETRY.textureWidth, vertex[4] / GEOMETRY.textureHeight)
                        .setOverlay(OverlayTexture.NO_OVERLAY)
                        .setLight(packedLight)
                        .setNormal(pose, nx, ny, nz);
            }
        }
        poseStack.popPose();
    }
}
'''
JAVA_OUT.parent.mkdir(parents=True, exist_ok=True)
JAVA_OUT.write_text(java_source, encoding="utf-8")
print(f"Scarlet Monarch imported: {len(model.get('elements', []))} cubes, "
      f"{sum(len(v) for v in groups.values())} textured faces, "
      f"{texture_width}x{texture_height} texture. Java renderer and runtime geometry data generated.")
