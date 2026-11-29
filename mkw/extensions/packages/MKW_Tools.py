# lapin: name="MKW Tools", version="1.0.2", requires="scripting"
# lapin: description="MKW Engineering & Solution – ปุ่มเครื่องมือ: Type มาตรฐาน MKW (ประตู หน้าต่าง ผนัง เสา คาน พื้น) และกำแพงกันดิน คสล. มีครีบ"
"""
MKW Tools สำหรับโปรแกรม Lapin (ฟรี MIT) – ใช้งานด้วยการกดปุ่ม ไม่ต้องสั่งผ่าน AI จึงไม่เสียโทเค็น

ปุ่มที่ได้ (แท็บ My tools กลุ่ม "MKW")
  1. Type มาตรฐาน MKW ....... ใส่ Type ประตู D1–D5 หน้าต่าง W1–W5 ผนัง ก่ออิฐ/อิฐมวลเบา เสา C1–C3 คาน B1–B3 พื้น S1–S2
                                 ลงโปรเจกต์ที่เปิดอยู่ (มีอยู่แล้วข้าม) แล้ววางประตูหน้าต่างด้วยปุ่ม Door/Window เดิมของ Lapin
  2. กำแพงกันดิน MKW ......... แผงกรอกขนาด (ค่าเริ่มต้น = กรณี 001 RW02-A1) -> ปุ่ม "สร้างกำแพง" สร้างฐาน Shear key ผนัง ครีบ
                                 ช่วงหักมุมขั้นบันได เป็นชิ้น IFC ทั้งชุดในขั้นเดียว (Ctrl+Z ย้อนได้ทีเดียว)
  3. ปริมาตรคอนกรีต MKW ...... สรุปปริมาตรคอนกรีตของชิ้นที่ปุ่ม 2 สร้าง แยกฐาน/Key/ผนัง/ครีบ (ใช้เทียบ BOQ)

ติดตั้ง: คัดลอกไฟล์นี้ไปที่ %APPDATA%\\ro.ciuntucbimstudio.lapin\\scripts\\  (ไฟล์ ติดตั้ง MKW Tools.bat ทำให้)
         -> ครั้งแรก: File > Preferences > Developer extras, Ctrl+K พิมพ์ Script > Mine > MKW_Tools > Run ครั้งเดียว ปุ่มขึ้นใน My tools ถาวร
ต้องมี: Lapin เดสก์ท็อป + Python 3.11 ขึ้นไป (ปุ่มสคริปต์ใช้ได้เฉพาะเดสก์ท็อป ไม่ใช่เว็บ)
"""
import math

CONC = "คอนกรีต คสล. fc' 240 ksc"

# =============================================================================================== 1) Type มาตรฐาน
_DOOR = dict(kind="door", sillHeight=0, frame=dict(depth=0.10, width=0.05, mullion=0.06, transom=0.06, offset=0),
             sash=dict(width=0.10, depth=0.06, leafThickness=0.04, glassThickness=0.024), rows=[1],
             board=dict(interior=0, exterior=0), threshold=0.02,
             materials=dict(frame="วงกบประตู", glass="กระจก", leaf="บานประตู", hardware="อุปกรณ์ประตู"), isDoor=True)
_WIN = dict(kind="window", frame=dict(depth=0.10, width=0.05, mullion=0.05, transom=0.05, offset=0),
            sash=dict(width=0.05, depth=0.05, leafThickness=0.04, glassThickness=0.006), rows=[1],
            board=dict(interior=0, exterior=0.05), threshold=0, isExternal=True,
            colors=dict(frame="#3a3d40", glass="#9cc8e8", leaf="#3a3d40"),
            materials=dict(frame="อลูมิเนียมอบสี", glass="กระจกใส 6 มม.", hardware="อุปกรณ์หน้าต่าง"), isDoor=False)


def _joinery(base, mark, name, w, h, cols, ops, glazed=False, sill=None, colors=None, external=None):
    s = dict(base, mark=mark, name=f"{mark} {name} {round(w * 1000)}×{round(h * 1000)}", width=w, height=h,
             columns=cols, panels=[dict(col=i, row=0, operation=o, colSpan=1, rowSpan=1, glazed=glazed) for i, o in enumerate(ops)])
    if sill is not None:
        s["sillHeight"] = sill
    if colors:
        s["colors"] = colors
    if external is not None:
        s["isExternal"] = external
    return s


WOOD = dict(frame="#8b5a2b", glass="#9cc8e8", leaf="#b07a45")
PVC = dict(frame="#e8e8e8", glass="#9cc8e8", leaf="#f2f2f2")
ALU = dict(frame="#3a3d40", glass="#9cc8e8", leaf="#3a3d40")

DOORS = [
    _joinery(_DOOR, "D1", "ประตูทางเข้า บานเปิดเดี่ยว ไม้จริง", 1.00, 2.20, [1], ["swing-left"], colors=WOOD, external=True),
    _joinery(_DOOR, "D2", "ประตูห้องนอน บานเปิดเดี่ยว", 0.90, 2.00, [1], ["swing-left"], colors=WOOD, external=False),
    _joinery(_DOOR, "D3", "ประตูห้องน้ำ บานเปิด PVC", 0.70, 2.00, [1], ["swing-left"], colors=PVC, external=False),
    _joinery(_DOOR, "D4", "ประตูบานคู่ เปิดออก", 1.60, 2.20, [1, 1], ["swing-left", "swing-right"], colors=WOOD, external=True),
    _joinery(_DOOR, "D5", "ประตูบานเลื่อนกระจก อลูมิเนียม 2 บาน", 1.80, 2.20, [1, 1], ["door-sliding-left", "door-sliding-right"],
             glazed=True, colors=ALU, external=True),
]
WINDOWS = [
    _joinery(_WIN, "W1", "หน้าต่างบานเลื่อน อลูมิเนียม", 1.20, 1.10, [1, 1], ["sliding-left", "sliding-right"], glazed=True, sill=1.00),
    _joinery(_WIN, "W2", "หน้าต่างบานเลื่อน อลูมิเนียม", 1.80, 1.10, [1, 1], ["sliding-left", "sliding-right"], glazed=True, sill=1.00),
    _joinery(_WIN, "W3", "หน้าต่างบานกระทุ้ง ห้องน้ำ", 0.60, 0.60, [1], ["top-hung"], glazed=True, sill=1.60),
    _joinery(_WIN, "W4", "หน้าต่างบานเปิดคู่ อลูมิเนียม", 1.20, 1.20, [1, 1], ["side-left", "side-right"], glazed=True, sill=0.90),
    _joinery(_WIN, "W5", "ช่องแสงกระจกติดตาย", 0.60, 1.20, [1], ["fixed"], glazed=True, sill=0.90),
]
WALLS = [  # (mark, ชื่อ, layers)
    ("WL1", "ผนังก่ออิฐมอญครึ่งแผ่น ฉาบปูน 2 ด้าน หนา 10 ซม.",
     [("ปูนฉาบ", 0.015, False), ("อิฐมอญ", 0.07, True), ("ปูนฉาบ", 0.015, False)]),
    ("WL2", "ผนังก่ออิฐมอญเต็มแผ่น ฉาบปูน 2 ด้าน หนา 20 ซม.",
     [("ปูนฉาบ", 0.015, False), ("อิฐมอญ", 0.17, True), ("ปูนฉาบ", 0.015, False)]),
    ("WL3", "ผนังอิฐมวลเบา 7.5 ซม. ฉาบปูน 2 ด้าน หนา 10 ซม.",
     [("ปูนฉาบอิฐมวลเบา", 0.0125, False), ("อิฐมวลเบา", 0.075, True), ("ปูนฉาบอิฐมวลเบา", 0.0125, False)]),
    ("WL4", "ผนังอิฐมวลเบา 10 ซม. ฉาบปูน 2 ด้าน หนา 12.5 ซม.",
     [("ปูนฉาบอิฐมวลเบา", 0.0125, False), ("อิฐมวลเบา", 0.10, True), ("ปูนฉาบอิฐมวลเบา", 0.0125, False)]),
    ("WL5", "ผนัง คสล. หนา 20 ซม. (ผนังรับแรง/ผนังลิฟต์)", [(CONC, 0.20, True)]),
]
COLUMNS = [("C1", 0.20, 0.20), ("C2", 0.25, 0.25), ("C3", 0.30, 0.30)]
BEAMS = [("B1", 0.20, 0.40), ("B2", 0.25, 0.50), ("B3", 0.30, 0.60)]
SLABS = [("S1", "พื้น คสล. หล่อในที่ หนา 12 ซม.", [("วัสดุปูผิว", 0.02, False), (CONC, 0.12, True)]),
         ("S2", "พื้นสำเร็จรูป + Topping หนา 5 ซม. (รวม 10 ซม.)", [("วัสดุปูผิว", 0.02, False), (CONC, 0.05, True),
                                                                  ("แผ่นพื้นสำเร็จรูป", 0.05, False)])]


def type_commands():
    """[(คลาส Type, ชื่อ, คำสั่ง, อาร์กิวเมนต์)] – ชุดเดียวใช้ทั้งปุ่ม และทำไฟล์แม่แบบ MKW_Template.lapin"""
    out = []
    for s in DOORS:
        out.append(("IfcDoorType", s["name"], "architecture.createJoineryType", {"spec": s}))
    for s in WINDOWS:
        out.append(("IfcWindowType", s["name"], "architecture.createJoineryType", {"spec": s}))
    for mark, name, layers in WALLS:
        out.append(("IfcWallType", f"{mark} {name}", "architecture.createWallType",
                    {"name": f"{mark} {name}", "mark": mark, "layers": [{"material": m, "thickness": t, "core": c} for m, t, c in layers]}))
    for mark, b, h in COLUMNS:
        n = f"{mark} เสา คสล. {round(b * 100)}×{round(h * 100)} ซม."
        out.append(("IfcColumnType", n, "structure.createColumnType",
                    {"name": n, "mark": mark, "material": CONC, "height": 3.0, "section": {"kind": "rectangle", "width": b, "depth": h}}))
    for mark, b, h in BEAMS:
        n = f"{mark} คาน คสล. {round(b * 100)}×{round(h * 100)} ซม."
        out.append(("IfcBeamType", n, "structure.createBeamType",
                    {"name": n, "mark": mark, "material": CONC, "section": {"kind": "rectangle", "width": b, "depth": h}}))
    for mark, name, layers in SLABS:
        out.append(("IfcSlabType", f"{mark} {name}", "architecture.createSlabType",
                    {"name": f"{mark} {name}", "mark": mark, "layers": [{"material": m, "thickness": t, "core": c} for m, t, c in layers]}))
    return out


# =============================================================================================== 2) กำแพงกันดิน
RW_DEFAULT = dict(  # กรณี 001 RW02-A1 (ตรงกับ rw_engine.INPUT / PLAN ของเคส)
    hs=8.30, tb=0.60, ts=0.55, toe=3.45, heel=0.60, Df=1.70, kw=0.85, kd=1.20,
    L=11.00, s=0.937, tbt=0.30, lb=3.45, lcx=0.40, hcx=2.367,
    L2=5.00, kink=30.0, steps=5, stepL=1.00, stepH=0.50, s2=0.937, lift=True, x0=0.0, y0=0.0, angle=0.0)


def _box(x0, x1, y0, y1, z0, z1):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return [[v[i] for i in q] for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3))]


def _prism(xc, t, outline):
    x0, x1 = xc - t / 2, xc + t / 2
    A = [(x0, y, z) for (y, z) in outline]
    B = [(x1, y, z) for (y, z) in outline]
    f = [A[::-1], B]
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        f.append([A[i], A[j], B[j], B[i]])
    return f


def _area(q):
    return abs(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))) / 2


def _signed_volume(faces):
    """ปริมาตรจากผิว (ทฤษฎีไดเวอร์เจนซ์): บวก = หน้าหันออกนอกชิ้น"""
    V = 0.0
    for p in faces:
        for i in range(1, len(p) - 1):
            a, b, c = p[0], p[i], p[i + 1]
            V += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return V


def _clip(poly, zlo, zhi):
    def cut(p, z, above):
        o = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]
            ia, ib = (a[1] >= z) if above else (a[1] <= z), (b[1] >= z) if above else (b[1] <= z)
            if ia:
                o.append(a)
            if ia != ib:
                t = (z - a[1]) / (b[1] - a[1])
                o.append((a[0] + t * (b[0] - a[0]), z))
        return o
    return cut(cut(poly, zlo, True), zhi, False)


def _rib(v, z0, z1):
    """รูปด้านข้างครีบ (y, z): ส่วนตั้งยื่น lcx + ส่วนลาดโคนสูง hcx (lcx = 0 หรือ hcx = 0: ครีบสามเหลี่ยม)"""
    lb = min(v['lb'], v['toe'])
    if v['lcx'] > 0 and v['hcx'] > 0:
        hk = min(v['hcx'], z1 - z0)
        return [(0, z0), (-lb, z0), (-v['lcx'], z0 + hk), (-v['lcx'], z1), (0, z1)]
    return [(0, z0), (-lb, z0), (0, z1)]


def rw_elements(v):
    """ชิ้นส่วนทั้งหมดของกำแพง: (ชื่อ, คลาส, (predefined, objectType), faces, ปริมาตร, กลุ่ม) – พิกัดจริง สนามหญ้า = ±0.00"""
    toe, ts, heel, tb, hs, tbt, kw, kd, L = (v[k] for k in ('toe', 'ts', 'heel', 'tb', 'hs', 'tbt', 'kw', 'kd', 'L'))
    H, B, Df = hs + tb, toe + ts + heel, v['Df']
    zc = tb + hs / 2 if v['lift'] else H
    a = math.radians(v['kink'])
    D, N = (-math.cos(a), math.sin(a)), (math.sin(a), math.cos(a))
    ca, sa = math.cos(math.radians(v['angle'])), math.sin(math.radians(v['angle']))

    def world(faces, trans=False):
        out = []
        for f in faces:
            g = []
            for (x, y, z) in f:
                if trans:
                    x, y = x * D[0] + y * N[0], x * D[1] + y * N[1]
                g.append([round(v['x0'] + x * ca - y * sa, 4), round(v['y0'] + x * sa + y * ca, 4), round(z - Df, 4)])
            out.append(g)
        if _signed_volume(out) < 0:          # ทุกหน้าหันออกนอกชิ้นเสมอ (ครีบวาดตามเข็ม / ช่วงหักมุมสะท้อนกลับด้าน)
            out = [g[::-1] for g in out]
        return {"faces": [{"outer": g} for g in out]}

    el = [("ฐานราก ช่วงเต็มความสูง", "IfcFooting", ("STRIP_FOOTING", None), world(_box(0, L, -toe, ts + heel, 0, tb)), L * B * tb, "ฐานราก"),
          (f"Shear key {kw:.2f}×{kd:.2f}", "IfcFooting", ("USERDEFINED", "SHEAR KEY"), world(_box(0, L, 0, kw, -kd, 0)), L * kw * kd, "Shear key")]
    lifts = [(tb, zc), (zc, H)] if zc < H else [(tb, H)]
    for n, (za, zb) in enumerate(lifts, 1):
        el.append((f"ผนัง คสล. หนา {ts:.2f} ยกที่ {n}", "IfcWall", ("SOLIDWALL", None), world(_box(0, L, 0, ts, za, zb)), L * ts * (zb - za), "ผนัง"))
    xs, x = [], L - 0.20
    while x >= 0.15:
        xs.insert(0, x)
        x -= v['s']
    for i, xc in enumerate(xs, 1):
        for n, (za, zb) in enumerate(lifts, 1):
            o = _clip(_rib(v, tb, H), za, zb)
            if len(o) >= 3 and _area(o) > 1e-6:
                el.append((f"ครีบค้ำ BT{i:02d} ยกที่ {n}", "IfcMember", ("USERDEFINED", "BUTTRESS"), world(_prism(xc, tbt, o)), _area(o) * tbt, "ครีบค้ำ"))
    if v['L2'] > 0 and v['steps'] > 0:
        for k in range(int(v['steps'])):
            s0, s1, zb = k * v['stepL'], (k + 1) * v['stepL'], (k + 1) * v['stepH']
            el.append((f"ฐานราก ขั้นที่ {k + 1}", "IfcFooting", ("STRIP_FOOTING", None), world(_box(s0, s1, -toe, ts + heel, zb, zb + tb), True), (s1 - s0) * B * tb, "ฐานราก"))
            el.append((f"Shear key ขั้นที่ {k + 1}", "IfcFooting", ("USERDEFINED", "SHEAR KEY"), world(_box(s0, s1, 0, kw, zb - kd, zb), True), (s1 - s0) * kw * kd, "Shear key"))
            el.append((f"ผนัง คสล. ขั้นที่ {k + 1}", "IfcWall", ("SOLIDWALL", None), world(_box(s0, s1, 0, ts, zb + tb, H), True), (s1 - s0) * ts * (H - zb - tb), "ผนัง"))
        sc, j = v['s2'], len(xs) + 1
        while sc < v['L2'] - 0.05:
            k = min(int(sc // v['stepL']), int(v['steps']) - 1)
            zb = (k + 1) * v['stepH']
            o = _rib(v, zb + tb, H)
            el.append((f"ครีบค้ำ BT{j:02d} ช่วงเปลี่ยนระดับ", "IfcMember", ("USERDEFINED", "BUTTRESS"), world(_prism(sc, tbt, o), True), _area(o) * tbt, "ครีบค้ำ"))
            sc += v['s2']
            j += 1
    return el


def rw_commands(v, storey_id=None, tag="RW"):
    out = []
    for name, cls, (pdt, ot), body, vol, grp in rw_elements(v):
        a = {"ifcClass": cls, "name": f"{tag} {name}", "body": body, "predefinedType": pdt, "owner": "script:MKW Tools",
             "material": {"name": CONC, "color": "#b9c0c8", "category": "Structure", "drawsAs": "reinforcedConcrete"},
             "attrs": {"mkwTool": "retaining-wall", "mkwTag": tag, "mkwGroup": grp, "mkwVolume_m3": round(vol, 3)}}
        if ot:
            a["objectType"] = ot
        if storey_id:
            a["storeyId"] = storey_id
        out.append(("element.createBody", a))
    return out


def rw_volumes(v):
    t = {}
    for *_, vol, grp in rw_elements(v):
        t[grp] = t.get(grp, 0) + vol
    return t


# =============================================================================================== 3) ปุ่มใน Lapin
try:
    import lapinbim as lapin
    _ui = getattr(lapin, 'ui', None)
except ImportError:          # นอก Lapin (ทดสอบ/ทำไฟล์แม่แบบ) ใช้ได้แค่ฟังก์ชันด้านบน
    lapin, _ui = None, None


def add_mkw_types():
    """ปุ่ม: Type มาตรฐาน MKW – ข้าม Type ที่มีชื่อเดียวกันอยู่แล้ว"""
    made, kept = 0, 0
    with lapin.batch("Type มาตรฐาน MKW"):
        for cls, name, cmd, args in type_commands():
            try:
                lapin.model.find(cls, name)
                kept += 1
                continue
            except Exception:
                pass
            lapin.execute(cmd, args)
            made += 1
    print(f"Type มาตรฐาน MKW: เพิ่ม {made} · มีอยู่แล้ว {kept}")


def make_wall(v):
    """ปุ่ม: สร้างกำแพง จากค่าในแผง"""
    p = dict(RW_DEFAULT)
    for k, val in (v or {}).items():
        if k in p and val is not None:
            p[k] = type(p[k])(val) if not isinstance(p[k], bool) else bool(val)
    storey = (v or {}).get('storey')
    sid = getattr(storey, 'id', storey) if storey else None
    tag = (v or {}).get('tag') or "RW"
    with lapin.batch(f"กำแพงกันดิน MKW {tag}"):
        for cmd, args in rw_commands(p, sid, tag):
            lapin.execute(cmd, args)
    vol = rw_volumes(p)
    print(f"สร้าง {tag}: " + " · ".join(f"{k} {x:.2f}" for k, x in vol.items()) + f" · รวม {sum(vol.values()):.2f} ลบ.ม.")


def concrete_summary():
    """ปุ่ม: ปริมาตรคอนกรีตของชิ้นที่ MKW Tools สร้าง"""
    t = {}
    for e in lapin.model:
        a = getattr(e, 'attrs', {}) or {}
        if a.get('mkwVolume_m3') is not None:
            key = (a.get('mkwTag', '-'), a.get('mkwGroup', '-'))
            t[key] = t.get(key, 0) + float(a['mkwVolume_m3'])
    if not t:
        print("ยังไม่มีชิ้นที่ MKW Tools สร้าง")
    for (tag, grp), vol in sorted(t.items()):
        print(f"{tag} {grp}: {vol:.2f} ลบ.ม.")


if _ui is not None:
    with _ui.panel("MKW"):
        _ui.tool("Type มาตรฐาน MKW", run=add_mkw_types, icon="layers",
                 tooltip="ประตู D1–D5 หน้าต่าง W1–W5 ผนัง WL1–WL5 เสา C1–C3 คาน B1–B3 พื้น S1–S2")
        pal = _ui.palette("กำแพงกันดิน MKW", icon="wall", tooltip="กำแพงกันดิน คสล. มีครีบค้ำ – ค่าเริ่มต้น กรณี 001 RW02-A1")
        pal.heading("กำแพงกันดิน คสล. มีครีบค้ำด้านหน้า")
        pal.text("หน่วย ม. · สนามหญ้า ±0.00 · ค่าเริ่มต้น = กรณี 001 RW02-A1")
        pal.field("tag", _ui.text("RW02", label="ชื่อกำแพง"))
        pal.field("storey", _ui.storey(label="ชั้นที่วาง"))
        pal.button("สร้างกำแพง", run=make_wall, icon="hammer")   # ปุ่มไว้บนสุด: จอเตี้ยก็กดได้ ไม่ต้องเลื่อน
        pal.separator()
        F = {"hs": "ผนังสูง (เหนือฐาน)", "tb": "ฐานหนา", "ts": "ผนังหนา", "toe": "Toe (ด้านครีบ)", "heel": "Heel (ด้านดิน)",
             "Df": "ระดับใต้ฐานจากสนาม", "kw": "Key กว้าง", "kd": "Key ลึก", "L": "ความยาวช่วงเต็ม", "s": "ระยะครีบ",
             "tbt": "ครีบหนา", "lb": "ครีบยาวที่ฐาน", "lcx": "ครีบส่วนตั้งยื่น", "hcx": "ครีบส่วนลาดสูง",
             "L2": "ช่วงหักมุมยาว (0 = ไม่มี)", "kink": "มุมหัก (องศา)", "steps": "จำนวนขั้นฐาน", "stepL": "ขั้นยาว",
             "stepH": "ขั้นสูง", "s2": "ระยะครีบช่วงหักมุม", "x0": "จุดเริ่ม X", "y0": "จุดเริ่ม Y", "angle": "หมุนแนวกำแพง (องศา)"}
        for k, label in F.items():
            pal.field(k, _ui.number(RW_DEFAULT[k], label=label, integer=(k == "steps"),
                                    unit="°" if k in ("kink", "angle") else (None if k == "steps" else "m")))
        pal.field("lift", _ui.checkbox(True, label="แบ่งผนัง+ครีบเป็น 2 ยกเท"))
        _ui.tool("ปริมาตรคอนกรีต MKW", run=concrete_summary, icon="ruler", tooltip="สรุปปริมาตรคอนกรีตของชิ้นที่ MKW Tools สร้าง")
