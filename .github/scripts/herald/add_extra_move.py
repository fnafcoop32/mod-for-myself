#!/usr/bin/env python3
"""Adds one extra Rift Herald combat move after the main integration patch."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: add_extra_move.py <path-to-herald-package>")
root = Path(sys.argv[1])

def update(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    if new in source:
        return
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected one integration anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

update("HeraldMove.java",
"""    BREACH(80,134,11,25,44,63), GRAVITY(80,165,15,57),
    STORM(94,173,12,28,51,74), ECLIPSE(114,0,20,78), DEATH(58,0,0);""",
"""    BREACH(80,134,11,25,44,63), GRAVITY(80,165,15,57),
    STORM(94,173,12,28,51,74), ECHO(82,196,8,24,42,60), ECLIPSE(114,0,20,78), DEATH(58,0,0);""")
update("HeraldMove.java",
"""            case STORM -> List.of(new Zone(o,a+pulse*Math.PI/3,1.9,12.5,.65,0),
                    new Zone(o,a+Math.PI+pulse*Math.PI/3,1.9,12.5,.65,0));
            case ECLIPSE -> List.of(new Zone(o,0,3.1,14,Math.PI,0));""",
"""            case STORM -> List.of(new Zone(o,a+pulse*Math.PI/3,1.9,12.5,.65,0),
                    new Zone(o,a+Math.PI+pulse*Math.PI/3,1.9,12.5,.65,0));
            case ECHO -> {
                double radius = 5.2 + pulse * 4.0;
                yield List.of(new Zone(o,0,radius-1.15,radius,Math.PI,0));
            }
            case ECLIPSE -> List.of(new Zone(o,0,3.1,14,Math.PI,0));""")
update("RiftHerald.java",
"""    private static final HeraldMove[] ATTACKS = {HeraldMove.CLEAVE,HeraldMove.CROSS,HeraldMove.LANCE,HeraldMove.BREACH,HeraldMove.GRAVITY,HeraldMove.STORM};""",
"""    private static final HeraldMove[] ATTACKS = {HeraldMove.CLEAVE,HeraldMove.CROSS,HeraldMove.LANCE,HeraldMove.BREACH,HeraldMove.GRAVITY,HeraldMove.STORM,HeraldMove.ECHO};""")
update("RiftHerald.java",
"""                case BREACH -> .93F; case GRAVITY -> .76F; case STORM -> 1.28F; default -> .62F;""",
"""                case BREACH -> .93F; case GRAVITY -> .76F; case STORM -> 1.28F; case ECHO -> .68F; default -> .62F;""")
update("RiftHerald.java",
"""                case GRAVITY -> phase()>=2 && d>=4*4 && d<19*19?15:0;
                case STORM -> phase()==3 && d<13*13?19:0; default -> 0;""",
"""                case GRAVITY -> phase()>=2 && d>=4*4 && d<19*19?15:0;
                case STORM -> phase()==3 && d<13*13?19:0;
                case ECHO -> phase()>=2 && d>=4*4 && d<14*14?(phase()==3?16:8):0;
                default -> 0;""")
update("RiftHerald.java",
"""        boolean heavy=m.ordinal()>=HeraldMove.BREACH.ordinal();""",
"""        boolean heavy=m==HeraldMove.BREACH || m==HeraldMove.GRAVITY
                || m==HeraldMove.STORM || m==HeraldMove.ECLIPSE;""")
update("client/HeraldModel.java",
"""            case STORM -> { shoulders.yRot+=a*.08F; left.zRot-=charge*1.03F; right.zRot+=charge*1.03F; halo.yRot+=charge*1.3F; }
            case ECLIPSE -> {""",
"""            case STORM -> { shoulders.yRot+=a*.08F; left.zRot-=charge*1.03F; right.zRot+=charge*1.03F; halo.yRot+=charge*1.3F; }
            case ECHO -> { shoulders.yRot+=Mth.sin(a*.12F)*.34F; left.zRot-=charge*.9F; right.zRot+=charge*.9F; halo.zRot-=a*.19F; halo.yRot+=charge*1.45F; body.y-=charge*3.5F; }
            case ECLIPSE -> {""")
update("client/HeraldRenderer.java",
"""                    if(m==HeraldMove.STORM || m==HeraldMove.ECLIPSE) {
                        double radius=zone.inner()+(zone.outer()-zone.inner())*(burst?1:charge);
                        arc(line,pose,v,radius,zone.angle()-zone.arc(),zone.angle()+zone.arc(),44,burst?c:0xffaa1a37);
                    }""",
"""                    if(m==HeraldMove.ECHO) {
                        double radius=zone.inner()+(zone.outer()-zone.inner())*(burst?1:charge);
                        arc(line,pose,v,radius,0,Math.PI*2,56,burst?c:0xffa51b3d);
                        tear(line,pose,v,radius*.48,2.1+charge*2.7,age*.085,burst?c:0xffd12b4b);
                    }
                    if(m==HeraldMove.STORM || m==HeraldMove.ECLIPSE) {
                        double radius=zone.inner()+(zone.outer()-zone.inner())*(burst?1:charge);
                        arc(line,pose,v,radius,zone.angle()-zone.arc(),zone.angle()+zone.arc(),44,burst?c:0xffaa1a37);
                    }""")

print("Rift Herald combat extension applied and verified.")
