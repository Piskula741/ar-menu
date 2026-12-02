"""Generate models/rubiks-cube.glb: a real-size (5.7 cm) Rubik's cube as a glTF binary.

Only needs numpy. Run:  python3 tools/make_rubiks_cube.py
The cube sits on the floor (y = 0) so it rests on the table in AR.
"""
import json, struct, pathlib
import numpy as np

SIZE = 0.057            # whole cube edge, metres (real Rubik's cube)
CELL = SIZE / 3
BODY = CELL * 0.98      # black plastic cubie
STICK = CELL * 0.84     # sticker edge
LIFT = 0.0004           # sticker sits just above the plastic

COLORS = {               # glTF baseColorFactor (linear RGB)
    "body":   (0.02, 0.02, 0.02),
    "white":  (0.90, 0.90, 0.90),
    "yellow": (1.00, 0.80, 0.00),
    "red":    (0.70, 0.02, 0.02),
    "orange": (1.00, 0.25, 0.00),
    "blue":   (0.00, 0.10, 0.65),
    "green":  (0.00, 0.45, 0.08),
}
# face normal -> sticker colour
FACES = {(0, 1, 0): "white", (0, -1, 0): "yellow", (0, 0, 1): "green",
         (0, 0, -1): "blue", (1, 0, 0): "red", (-1, 0, 0): "orange"}


def quad(center, normal, half):
    n = np.array(normal, float)
    # two tangents perpendicular to n
    u = np.array([n[1], n[2], n[0]], float)
    v = np.cross(n, u)
    c = np.array(center, float)
    pts = [c + half * (-u - v), c + half * (u - v), c + half * (u + v), c + half * (-u + v)]
    # make winding counter-clockwise when seen from the normal side
    if np.dot(np.cross(pts[1] - pts[0], pts[2] - pts[0]), n) < 0:
        pts = pts[::-1]
    return pts, n


prims = {k: ([], [], []) for k in COLORS}  # positions, normals, indices


def add_quad(key, center, normal, half):
    pos, nor, idx = prims[key]
    pts, n = quad(center, normal, half)
    base = len(pos)
    pos.extend(pts)
    nor.extend([n] * 4)
    idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])


for x in (-1, 0, 1):
    for y in (-1, 0, 1):
        for z in (-1, 0, 1):
            c = np.array([x, y, z], float) * CELL + np.array([0, SIZE / 2, 0])
            for normal, color in FACES.items():
                n = np.array(normal, float)
                add_quad("body", c + n * BODY / 2, normal, BODY / 2)
                if np.dot(n, [x, y, z]) == 1:  # outward-facing side
                    add_quad(color, c + n * (BODY / 2 + LIFT), normal, STICK / 2)

# ---- pack into GLB ----
blob = bytearray()
views, accessors, primitives, materials = [], [], [], []


def push(data, target, comp, typ, count, minmax=None):
    while len(blob) % 4:
        blob.append(0)
    off = len(blob)
    blob.extend(data)
    views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data), "target": target})
    acc = {"bufferView": len(views) - 1, "componentType": comp, "count": count, "type": typ}
    if minmax:
        acc["min"], acc["max"] = minmax
    accessors.append(acc)
    return len(accessors) - 1


for i, (key, (pos, nor, idx)) in enumerate(prims.items()):
    p = np.array(pos, np.float32)
    nn = np.array(nor, np.float32)
    ii = np.array(idx, np.uint32)
    a_p = push(p.tobytes(), 34962, 5126, "VEC3", len(p), (p.min(0).tolist(), p.max(0).tolist()))
    a_n = push(nn.tobytes(), 34962, 5126, "VEC3", len(nn))
    a_i = push(ii.tobytes(), 34963, 5125, "SCALAR", len(ii))
    rgb = COLORS[key]
    materials.append({"name": key, "pbrMetallicRoughness": {
        "baseColorFactor": [*rgb, 1.0], "metallicFactor": 0.0,
        "roughnessFactor": 0.55 if key == "body" else 0.3}})
    primitives.append({"attributes": {"POSITION": a_p, "NORMAL": a_n}, "indices": a_i, "material": i})

gltf = {
    "asset": {"version": "2.0", "generator": "make_rubiks_cube.py"},
    "scene": 0, "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": "RubiksCube"}],
    "meshes": [{"name": "RubiksCube", "primitives": primitives}],
    "materials": materials, "accessors": accessors, "bufferViews": views,
    "buffers": [{"byteLength": len(blob)}],
}
js = json.dumps(gltf, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
blob += b"\0" * (-len(blob) % 4)
glb = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob))
glb += struct.pack("<II", len(js), 0x4E4F534A) + js
glb += struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)

out = pathlib.Path(__file__).resolve().parent.parent / "models" / "rubiks-cube.glb"
out.write_bytes(glb)
print(f"wrote {out} ({len(glb)/1024:.1f} KB)")
