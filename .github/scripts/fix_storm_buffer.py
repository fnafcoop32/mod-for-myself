from pathlib import Path

path = Path("src/main/java/com/example/riftlord/StormClient.java")
source = path.read_text(encoding="utf-8")

old = """        // Small drifting obsidian splinters remain close to the cross arms.
        for (int i = 0; i < 24; i++) {
            int arm = i % 4;
            double d = (16 + (i / 4) * 10.0) * opening;
            double sideOffset = ((i / 4) % 2 == 0 ? 1 : -1) * (1.3 + (i % 3) * 0.55);
            double angle = arm * Math.PI * 0.5;
            Vec3 p = c.add(Math.cos(angle) * d - Math.sin(angle) * sideOffset,
                    1.2 + (i % 5) * 0.65 + Math.sin(age * 0.06 + i) * 0.42,
                    Math.sin(angle) * d + Math.cos(angle) * sideOffset);
            Vec3 vertical = new Vec3(0.12 * Math.sin(i), 0.55 + (i % 4) * 0.14, 0.12 * Math.cos(i));
            Vec3 tangent = new Vec3(-Math.sin(angle), 0, Math.cos(angle)).scale(0.65 + (i % 3) * 0.18);
            DomainRender.quad(darkFor(buffers), matrix, p.add(vertical), p.add(tangent),
                    p.subtract(vertical), p.subtract(tangent), 10, 2, 7, 255);
            DomainRender.line(glow, matrix, p.add(vertical), p.subtract(vertical), tangent.normalize(),
                    0.055, 235, 16, 38, 230);
        }
        Fx.end(buffers);"""

new = """        // VertexConsumer is valid only while its RenderType batch is active.
        // Never switch from lightning to debugQuads and then reuse the old glow consumer.
        Fx.end(buffers);
        dark = Fx.dark(buffers);
        for (int i = 0; i < 24; i++) {
            int arm = i % 4;
            double d = (16 + (i / 4) * 10.0) * opening;
            double sideOffset = ((i / 4) % 2 == 0 ? 1 : -1) * (1.3 + (i % 3) * 0.55);
            double angle = arm * Math.PI * 0.5;
            Vec3 p = c.add(Math.cos(angle) * d - Math.sin(angle) * sideOffset,
                    1.2 + (i % 5) * 0.65 + Math.sin(age * 0.06 + i) * 0.42,
                    Math.sin(angle) * d + Math.cos(angle) * sideOffset);
            Vec3 vertical = new Vec3(0.12 * Math.sin(i), 0.55 + (i % 4) * 0.14, 0.12 * Math.cos(i));
            Vec3 tangent = new Vec3(-Math.sin(angle), 0, Math.cos(angle)).scale(0.65 + (i % 3) * 0.18);
            DomainRender.quad(dark, matrix, p.add(vertical), p.add(tangent),
                    p.subtract(vertical), p.subtract(tangent), 10, 2, 7, 255);
        }
        Fx.end(buffers);

        glow = Fx.glow(buffers);
        for (int i = 0; i < 24; i++) {
            int arm = i % 4;
            double d = (16 + (i / 4) * 10.0) * opening;
            double sideOffset = ((i / 4) % 2 == 0 ? 1 : -1) * (1.3 + (i % 3) * 0.55);
            double angle = arm * Math.PI * 0.5;
            Vec3 p = c.add(Math.cos(angle) * d - Math.sin(angle) * sideOffset,
                    1.2 + (i % 5) * 0.65 + Math.sin(age * 0.06 + i) * 0.42,
                    Math.sin(angle) * d + Math.cos(angle) * sideOffset);
            Vec3 vertical = new Vec3(0.12 * Math.sin(i), 0.55 + (i % 4) * 0.14, 0.12 * Math.cos(i));
            Vec3 tangent = new Vec3(-Math.sin(angle), 0, Math.cos(angle)).scale(0.65 + (i % 3) * 0.18);
            DomainRender.line(glow, matrix, p.add(vertical), p.subtract(vertical), tangent.normalize(),
                    0.055, 235, 16, 38, 230);
        }
        Fx.end(buffers);"""

count = source.count(old)
if count != 1:
    raise SystemExit(f"Expected one unsafe shard-render block, found {count}. Refusing to edit a different source version.")

source = source.replace(old, new, 1)
if "darkFor(buffers)" in source:
    raise SystemExit("Unsafe buffer switch remains after the patch.")
path.write_text(source, encoding="utf-8")
print("StormClient render batches repaired: dark geometry and glow geometry are now separate.")
