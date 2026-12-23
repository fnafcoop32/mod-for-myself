from pathlib import Path

JAVA = Path("src/main/java/com/example/riftlord")


def replace_once(path: Path, old: str, new: str, label: str):
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one matching source block, found {count}.")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


visual_path = JAVA / "RiftTearVisual.java"
replace_once(
    visual_path,
    """        } else if (stage == 3) {
            open = 1.0 - Math.max(0.0, Math.min(1.0, age / 15.0));
        } else {""",
    """        } else if (stage == 3) {
            open = 1.0 - Math.max(0.0, Math.min(1.0, age / 15.0));
        } else if (stage == 5) {
            // The arrival rift closes continuously over two minutes.
            double progress = Math.max(0.0, Math.min(1.0, age / 2400.0));
            double eased = progress * progress * (3.0 - 2.0 * progress);
            open = 1.0 - eased;
        } else {""",
    "arrival rift closing animation",
)
client_path = JAVA / "RiftIntroClient.java"
replace_once(client_path, "pose.scale(4.8F, 4.8F, 1.0F);",
             "pose.scale(5.9F, 5.9F, 1.0F);", "arrival rift scale")
replace_once(client_path, "visualAge, visualAge, 2400);",
             "visualAge, visualAge, active ? 2 : 5);", "arrival rift open/close stages")
print("Arrival rift visuals updated without any Blockbench integration.")
