from pathlib import Path
import re

path = Path("src/main/java/com/example/riftlord/StormClient.java")
source = path.read_text(encoding="utf-8")
pattern = re.compile(r"(?ms)^    private static void sky\(.*?^    \}")

replacement = """    private static void sky(net.minecraft.client.renderer.MultiBufferSource.BufferSource buffers, Matrix4f matrix,
                            Vec3 center, float age, int life) {
        // A tall, luminous tear standing in the air. No opaque black disc: the opening
        // is readable as a fractured spatial seam, with energy visible inside it.
        double opening = smooth(age / 22.0)
                * (1.0 - smooth((age - (life - 52.0)) / 52.0));
        if (opening <= 0.001) return;

        double pulse = 0.96 + 0.09 * Math.sin(age * 0.19);
        double width = 3.35 * opening * pulse;
        double height = 10.8 * opening * pulse;
        double yaw = 0.32 * Math.sin(age * 0.012);
        Vec3 across = new Vec3(Math.cos(yaw), 0, Math.sin(yaw));
        Vec3 normal = new Vec3(-Math.sin(yaw), 0, Math.cos(yaw));
        Vec3 up = new Vec3(0, 1, 0);
        Vec3 c = center.add(0, 0.18 + Math.sin(age * 0.10) * 0.12, 0);

        VertexConsumer glow = Fx.glow(buffers);

        // Three layered, jagged edges create the bright silhouette of the rift.
        Vec3[] edge = new Vec3[65];
        for (int i = 0; i <= 64; i++) {
            double a = i * Math.PI * 2.0 / 64.0;
            double jag = Math.sin(i * 2.31 + age * 0.17) * 0.34
                    + Math.sin(i * 0.71 - age * 0.11) * 0.19;
            double x = Math.cos(a) * (width + jag);
            double y = Math.sin(a) * (height + jag * 0.55);
            double depth = Math.sin(i * 1.37 + age * 0.13) * 0.22;
            edge[i] = c.add(across.scale(x)).add(up.scale(y)).add(normal.scale(depth));
        }
        for (int i = 0; i < 64; i++) {
            DomainRender.line(glow, matrix, edge[i], edge[i + 1], normal,
                    0.24, 74, 0, 22, (int) (210 * opening));
            DomainRender.line(glow, matrix, edge[i], edge[i + 1], normal,
                    0.105, 230, 8, 48, (int) (250 * opening));
            DomainRender.line(glow, matrix, edge[i], edge[i + 1], normal,
                    0.035, 255, 104, 132, (int) (255 * opening));
        }

        // The inside is crossed by branching plasma filaments, not a featureless dark void.
        Vec3 last = null;
        for (int i = 0; i <= 28; i++) {
            double t = i / 28.0;
            double y = (t - 0.5) * height * 1.78;
            double x = Math.sin(t * 19.0 + age * 0.16) * width * 0.23
                    + Math.sin(t * 43.0 - age * 0.08) * width * 0.09;
            Vec3 p = c.add(across.scale(x)).add(up.scale(y))
                    .add(normal.scale(0.35 + Math.sin(t * 31 + age * 0.12) * 0.16));
            if (last != null) {
                DomainRender.line(glow, matrix, last, p, normal, 0.17,
                        120, 0, 32, (int) (205 * opening));
                DomainRender.line(glow, matrix, last, p, normal, 0.055,
                        255, 34, 82, (int) (255 * opening));
            }
            if (i > 2 && i % 4 == 0) {
                Vec3 rim = edge[(i * 2 + 5) % 64];
                DomainRender.line(glow, matrix, p, rim, normal, 0.045,
                        230, 12, 68, (int) (190 * opening));
            }
            last = p;
        }

        // Broken air-ripple ellipses surround the tear at three depths.
        for (int band = 0; band < 3; band++) {
            double bw = width + 1.05 + band * 0.92;
            double bh = height + 1.15 + band * 1.05;
            for (int i = 0; i < 56; i++) {
                if ((i + band * 7) % (11 + band) == 0) continue;
                double a0 = i * Math.PI * 2.0 / 56.0;
                double a1 = (i + 1) * Math.PI * 2.0 / 56.0;
                double w0 = Math.sin(a0 * 7.0 + age * 0.12 + band) * 0.22;
                double w1 = Math.sin(a1 * 7.0 + age * 0.12 + band) * 0.22;
                Vec3 p0 = c.add(across.scale(Math.cos(a0) * (bw + w0)))
                        .add(up.scale(Math.sin(a0) * (bh + w0)))
                        .add(normal.scale((band - 1) * 0.34));
                Vec3 p1 = c.add(across.scale(Math.cos(a1) * (bw + w1)))
                        .add(up.scale(Math.sin(a1) * (bh + w1)))
                        .add(normal.scale((band - 1) * 0.34));
                DomainRender.line(glow, matrix, p0, p1, normal,
                        0.045, 120 + band * 25, 0, 74 + band * 20,
                        (int) ((105 - band * 18) * opening));
            }
        }

        // A hot, pulsing nucleus near the centre, with vertical-plane rings.
        Vec3 core = c.add(normal.scale(0.62));
        double coreWidth = 0.92 * (0.88 + 0.20 * Math.sin(age * 0.25));
        double coreHeight = 1.42 * (0.88 + 0.20 * Math.sin(age * 0.25));
        for (int ring = 0; ring < 3; ring++) {
            double rw = coreWidth * (1.0 + ring * 0.58);
            double rh = coreHeight * (1.0 + ring * 0.42);
            for (int i = 0; i < 32; i++) {
                double a0 = i * Math.PI * 2.0 / 32.0;
                double a1 = (i + 1) * Math.PI * 2.0 / 32.0;
                Vec3 p0 = core.add(across.scale(Math.cos(a0) * rw)).add(up.scale(Math.sin(a0) * rh));
                Vec3 p1 = core.add(across.scale(Math.cos(a1) * rw)).add(up.scale(Math.sin(a1) * rh));
                DomainRender.line(glow, matrix, p0, p1, normal,
                        ring == 0 ? 0.13 : 0.055,
                        ring == 0 ? 255 : 195, ring == 0 ? 38 : 8, ring == 0 ? 92 : 56,
                        (int) ((ring == 0 ? 240 : 150) * opening));
            }
        }

        // Small suspended splinters peel from the rim and orbit the opening.
        for (int i = 0; i < 14; i++) {
            double a = i * Math.PI * 2.0 / 14.0 + age * 0.018;
            Vec3 p = c.add(across.scale(Math.cos(a) * (width + 0.55 + (i % 3) * 0.24)))
                    .add(up.scale(Math.sin(a) * (height + 0.45 + (i % 4) * 0.22)))
                    .add(normal.scale(Math.sin(age * 0.08 + i) * 0.42));
            Vec3 tip = p.add(across.scale(Math.sin(i * 2.1) * 0.34))
                    .add(up.scale((i % 2 == 0 ? 0.72 : -0.72)));
            Vec3 side = normal.scale(0.13).add(across.scale(0.12));
            DomainRender.quad(glow, matrix, p.add(side), tip, p.subtract(side), p,
                    190, 8, 46, (int) (210 * opening));
        }
        Fx.end(buffers);
    }"""

match = pattern.search(source)
if match is None:
    raise SystemExit("Current StormClient sky renderer was not found.")
source = source[:match.start()] + replacement + source[match.end():]
path.write_text(source, encoding="utf-8")
print("Rift portal renderer changed to a large vertical luminous tear with plasma filaments, air ripples, pulsing core and fade.")
