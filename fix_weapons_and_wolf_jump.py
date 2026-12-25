"""Последний шаг сборки: настоящие 3D-модели посоха, кунаи и косы + прыжок Волка разлома.

Запуск: python fix_weapons_and_wolf_jump.py <путь к src/main>
"""
import json, math, random, sys
from pathlib import Path
from PIL import Image

ROOT = Path(sys.argv[1])
ASSETS = ROOT / "resources/assets/riftlord"
JAVA = ROOT / "java/com/example/riftlord"

# ------------------------------------------------------------------ текстура 64x64, плитки 16x16
TILES = {
    "iron": (0, 0, (44, 30, 44)), "wrap": (1, 0, (26, 10, 20)), "gold": (2, 0, (150, 26, 52)),
    "blade": (3, 0, (66, 52, 72)), "edge": (0, 1, (232, 34, 70)), "gem": (1, 1, (255, 70, 104)),
    "black": (2, 1, (18, 8, 16)), "light": (3, 1, (255, 176, 190)),
}

def texture(seed):
    rnd = random.Random(seed)
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 255))
    for name, (tx, ty, base) in TILES.items():
        for y in range(16):
            for x in range(16):
                k = 1.12 - 0.016 * y + rnd.choice((-0.07, 0, 0, 0.06))
                if name == "wrap" and (x + y) % 5 == 0: k *= 2.4
                if name == "blade" and x % 6 == 2: k *= 1.3
                if name in ("gold", "iron", "blade") and (x % 8 == 0 or y % 8 == 0): k *= 1.45
                if name == "gem" and abs(x % 8 - 3.5) + abs(y % 8 - 3.5) < 2.5: k *= 1.35
                img.putpixel((tx * 16 + x, ty * 16 + y), tuple(min(255, int(c * k)) for c in base) + (255,))
    return img

# ------------------------------------------------------------------ элементы
def box(material, x0, y0, z0, x1, y1, z1, angle=0, origin=(8, 8, 8), glow=False):
    tx, ty, _ = TILES[material]
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    faces = {}
    for face, (w, h) in dict(north=(dx, dy), south=(dx, dy), east=(dz, dy), west=(dz, dy),
                             up=(dx, dz), down=(dx, dz)).items():
        # UV измеряется в 0..16 по всей текстуре, одна плитка занимает 4 единицы.
        u, v = tx * 4, ty * 4
        faces[face] = {"uv": [u, v, u + max(0.5, min(4, w)), v + max(0.5, min(4, h))], "texture": "#layer0"}
    element = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}
    if angle:
        assert angle in (-45, -22.5, 22.5, 45), angle  # другие углы Minecraft 1.21.1 не принимает
        element["rotation"] = {"origin": list(origin), "axis": "z", "angle": angle}
    if glow:
        element["shade"] = False
    return element

def slab(material, cx, y0, y1, half_w, half_d, **kw):
    return box(material, cx - half_w, y0, 8 - half_d, cx + half_w, y1, 8 + half_d, **kw)

def staff():
    e = [slab("iron", 8, -10, 19, 0.7, 0.7), slab("gold", 8, -12, -10, 1.1, 1.1),
         slab("gem", 8, -13.5, -12, 0.6, 0.6, glow=True), slab("wrap", 8, 1, 10, 0.95, 0.95),
         slab("gold", 8, 0, 1, 1.15, 1.15), slab("gold", 8, 10, 11, 1.15, 1.15),
         slab("gold", 8, 17, 19, 1.5, 1.5), slab("black", 8, 19, 20.5, 2.6, 1.3)]
    for side in (-1, 1):  # два когтя вокруг кристалла
        for mat, x, y0, y1, w in (("black", 3.3, 20, 24, 0.8), ("black", 4.0, 23.5, 27, 0.65),
                                  ("edge", 3.2, 26.5, 29, 0.5), ("edge", 2.3, 28.5, 30.5, 0.35),
                                  ("gold", 5.1, 21, 23, 0.5)):
            e.append(slab(mat, 8 + side * x, y0, y1, w, 0.8))
    e += [box("gem", 6.1, 22.6, 6.6, 9.9, 26.4, 9.4, angle=45, origin=(8, 24.5, 8), glow=True),
          box("light", 7.1, 23.6, 6.2, 8.9, 25.4, 9.8, angle=45, origin=(8, 24.5, 8), glow=True)]
    return e

def kunai():
    e = [  # кольцо на рукояти
         box("gold", 5.6, -3, 7.3, 10.4, -1.9, 8.7), box("gold", 5.6, 0.9, 7.3, 10.4, 2.0, 8.7),
         box("gold", 5.6, -1.9, 7.3, 6.7, 0.9, 8.7), box("gold", 9.3, -1.9, 7.3, 10.4, 0.9, 8.7),
         slab("wrap", 8, 2, 8, 0.8, 0.8), slab("gold", 8, 8, 9.2, 2.6, 0.95),
         slab("gem", 8, 8.1, 9.1, 0.6, 1.15, glow=True)]
    # клинок: ромб, сужающийся к острию
    for y0, y1, w in ((9.2, 10.6, 1.3), (10.6, 12.2, 2.3), (12.2, 14, 3.0), (14, 15.8, 2.5),
                      (15.8, 17.6, 2.0), (17.6, 19.4, 1.45), (19.4, 21, 0.9), (21, 22.3, 0.4)):
        e.append(slab("blade", 8, y0, y1, w, 0.45))
        e.append(slab("edge", 8 - w - 0.2, y0, y1, 0.22, 0.25, glow=True))
        e.append(slab("edge", 8 + w + 0.2, y0, y1, 0.22, 0.25, glow=True))
    e.append(slab("edge", 8, 9.5, 20, 0.22, 0.65, glow=True))
    return e

def scythe():
    e = [slab("iron", 8, -12, 25, 0.75, 0.75), slab("gold", 8, -13.5, -12, 1.1, 1.1),
         slab("wrap", 8, -3, 5, 1.0, 1.0), slab("wrap", 8, 10, 15, 1.0, 1.0),
         slab("gold", 8, 21, 22.2, 1.2, 1.2), slab("black", 8, 22.2, 28, 1.7, 1.2),
         slab("gem", 8, 23.8, 26.4, 0.9, 1.45, glow=True), slab("edge", 8, 28, 30.5, 0.6, 0.6)]
    # лезвие: дуга уходит влево и опускается к острию
    steps = 16
    for i in range(steps):
        x1 = 6.6 - i * 1.25
        x0 = x1 - 1.3
        t = i / (steps - 1)
        top = 28.2 + 2.6 * math.sin(t * math.pi * 0.75) - 10.5 * t ** 2
        height = 5.6 * (1 - t) + 0.7
        x0, x1, top, bottom = (round(v, 2) for v in (x0, x1, top, top - height))
        e.append(box("blade", x0, bottom + 0.6, 7.55, x1, top, 8.45))
        e.append(box("black", x0, top, 7.35, x1, round(top + 0.6, 2), 8.65))
        e.append(box("edge", x0, bottom, 7.75, x1, round(bottom + 0.6, 2), 8.25, glow=True))
    e += [slab("edge", 10.6, 25.5, 27, 1.2, 0.5), slab("edge", 12, 26.5, 28, 0.6, 0.35)]
    return e

def display(grip, third, first, gui_scale, centre):
    """Модель вертикальная (+Y — остриё). grip — высота хвата, centre — середина для инвентаря."""
    g = grip - 8
    r3, r1 = math.radians(10), math.radians(-20)
    cx, cy = centre[0] - 8, centre[1] - 8
    c, s = math.cos(math.radians(-45)), math.sin(math.radians(-45))
    n = lambda *v: [round(a, 2) for a in v]
    return {
        "thirdperson_righthand": {"rotation": [0, -90, 10], "scale": [third] * 3,
                                  "translation": n(0, -1.9 - third * g * math.cos(r3), 1.5 + third * g * math.sin(r3))},
        "firstperson_righthand": {"rotation": [0, -90, -20], "scale": [first] * 3,
                                  "translation": n(1.13, -1.3 - first * g * math.cos(r1), -0.5 + first * g * math.sin(r1))},
        "gui": {"rotation": [0, 0, -45], "scale": [gui_scale] * 3,
                "translation": n(-gui_scale * (c * cx - s * cy), -gui_scale * (s * cx + c * cy), 0)},
        "ground": {"translation": [0, 3, 0], "scale": [0.55] * 3},
        "fixed": {"rotation": [0, 180, -45], "scale": [gui_scale] * 3},
    }

WEAPONS = {
    "rift_staff": (staff(), display(5.5, 0.8, 0.55, 0.47, (8, 8.5))),
    "rift_kunai": (kunai(), display(5.0, 0.8, 0.65, 0.78, (8, 9.6))),
    "rift_scythe": (scythe(), display(1.0, 0.95, 0.55, 0.43, (1.0, 9.0))),
}
for index, (name, (elements, transforms)) in enumerate(WEAPONS.items()):
    for el in elements:
        assert all(-16 <= v <= 32 for v in el["from"] + el["to"]), (name, el)
    # ВАЖНО: без "parent". С parent item/handheld игра выбрасывает elements и рисует атлас плоско.
    model = {"gui_light": "front", "textures": {"layer0": f"riftlord:item/{name}", "particle": f"riftlord:item/{name}"},
             "elements": elements, "display": transforms}
    (ASSETS / f"models/item/{name}.json").write_text(json.dumps(model, indent=1), encoding="utf-8")
    texture(index + 11).save(ASSETS / f"textures/item/{name}.png")
print("Weapon models rebuilt:", {n: len(w[0]) for n, w in WEAPONS.items()})

# ------------------------------------------------------------------ Волк разлома
if not JAVA.is_dir():
    sys.exit(0)

def patch(file, start, end, new):
    """Заменяет текст от start (включительно) до end (не включая); оба якоря обязательны."""
    path = JAVA / file
    source = path.read_text(encoding="utf-8")
    a = source.index(start)
    b = source.index(end, a + len(start))
    path.write_text(source[:a] + new + source[b:], encoding="utf-8")

# Верхом волком управляет клиент игрока, поэтому прыжок выполняется там, а сервер даёт только эффекты.
patch("RiftWolf.java", "        if (level().isClientSide) return;\n", "\n        int runeTicks",
      """        if (level().isClientSide) {
            if (jumpResetDelay > 0) jumpResetDelay--;
            else if (onGround()) jumpsUsed = 0;
            return;
        }
""")
patch("RiftWolf.java", "    static void handleJumpRequest(Player rider) {", "    @Override\n    public void travel(",
      """    /** Клиент наездника. Возвращает 0 — прыжка нет, 1 — обычный, 2 — двойной по руне. */
    int performRiderJump(Player rider) {
        if (!level().isClientSide || !isAlive() || isRecalling()
                || getControllingPassenger() != rider || !isOwnedBy(rider)) return 0;
        boolean grounded = jumpResetDelay == 0
                && (onGround() || !level().noCollision(this, getBoundingBox().move(0.0, -0.2, 0.0)));
        int kind;
        if (grounded) kind = 1;
        else if (jumpsUsed < 2) kind = 2;  // в воздухе, в том числе после схода с уступа
        else return 0;
        jumpsUsed = kind;
        jumpResetDelay = 5;
        Vec3 velocity = getDeltaMovement();
        Vec3 forward = horizontalForward();
        double boost = kind == 1 ? 0.10 : 0.18;
        setOnGround(false);
        setDeltaMovement(velocity.x + forward.x * boost, kind == 1 ? 0.88 : 1.05,
                velocity.z + forward.z * boost);
        hasImpulse = true;
        return kind;
    }

    /** Сервер: звук, руна и анимация. Физику уже посчитал клиент. */
    static void handleJumpRequest(Player rider, int kind) {
        if (rider == null || !(rider.getVehicle() instanceof RiftWolf wolf)
                || !(wolf.level() instanceof ServerLevel server) || wolf.isRecalling()
                || wolf.getControllingPassenger() != rider || !wolf.isOwnedBy(rider)
                || wolf.tickCount - wolf.lastJumpEffectTick < 4) return;
        wolf.lastJumpEffectTick = wolf.tickCount;
        if (kind == 1) {
            server.playSound(null, wolf.blockPosition(), SoundEvents.WOLF_STEP,
                    SoundSource.NEUTRAL, 0.9F, 0.72F);
        } else if (kind == 2) {
            wolf.entityData.set(RUNE_JUMP_TICKS, 18);
            RiftWolfSummoning.spawnJumpRune(server, wolf.position(), wolf.getYRot());
            server.playSound(null, wolf.blockPosition(), SoundEvents.RESPAWN_ANCHOR_CHARGE,
                    SoundSource.NEUTRAL, 0.88F, 1.55F);
        }
    }

    /** Двойной прыжок поднимает выше безопасной высоты: ни волк, ни наездник урона не получают. */
    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

""")
patch("RiftWolf.java", "    private int jumpsUsed;\n", "    private int jumpResetDelay;",
      "    private int jumpsUsed;\n    private int lastJumpEffectTick = -100;\n")
patch("Client.java", "        if (jumpDown && !wolfJumpKeyWasDown) {", "        wolfJumpKeyWasDown = jumpDown;",
      """        if (jumpDown && !wolfJumpKeyWasDown && mc.player.getVehicle() instanceof RiftWolf wolf) {
            int kind = wolf.performRiderJump(mc.player);
            if (kind > 0) PacketDistributor.sendToServer(new RiftWolfJumpPayload(kind));
        }
""")
lord = JAVA / "RiftLord.java"
text = lord.read_text(encoding="utf-8")
old = "RiftWolf.handleJumpRequest(ctx.player())"
assert text.count(old) == 1, "payload handler not found"
lord.write_text(text.replace(old, "RiftWolf.handleJumpRequest(ctx.player(), payload.press())"), encoding="utf-8")
print("Rift Wolf: client-side jump and double jump installed.")
