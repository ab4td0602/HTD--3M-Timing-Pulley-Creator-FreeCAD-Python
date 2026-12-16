# ==============================================================================
# MIT License
#
# Copyright (c) 2026 ab4td0602
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# ==============================================================================
# DISCLAIMER & DESIGN LIMITATIONS:
# - Provided as-is for shop prototyping, CNC/motion experiments, and reference.
#   Verify all fits, clearances, torque loads, and safety guardrails empirically
#   before putting parts into service.
# - Practical tooth range: 14T-84T is generally recommended for belt bending
#   life and PETG wall strength. Very small counts (10T-13T) can yield thin or
#   negative radial walls between the shaft bore and tooth root circle (for
#   example, 10T has a ~6.35 mm root diameter, and 12T with an 8.0 mm bore has
#   only ~0.13 mm radial wall under the roots). For a 10.0 mm bore (SFU1604/5
#   screw ends), aim for 16T+ (18T-20T+ preferred) so tooth roots clear the
#   10.0 mm bore cleanly.
# - Flange ID & boss sizing by shaft bore: Bores <= 8.0 mm use an 11.0 mm ID
#   flange with a 10.70 mm OD boss (0.15 mm radial fit clearance); a 10.0 mm
#   bore uses a 12.5 mm ID flange with a 12.20 mm OD boss (1.10 mm radial wall
#   over the 10.0 mm bore and 0.15 mm radial fit clearance).
# - Bolted vs. glue transition: With FLANGE_BOLT_CIRCLE_DIA = 17.5 mm and 3x M2
#   flat-head screws (1.69 mm pilot = 60% thread engagement) and a 1.00 mm
#   minimum root-to-pilot wall, bolted mode requires at least a 21.19 mm root
#   diameter (26T+), while smaller tooth counts fall back to the glue-mount boss
#   for the printable flange.
# - At 17.5 mm BCD (8.75 mm radius) with a 4.0 mm M2 head (2.0 mm radius), the
#   inner edge of the countersink sits at radius 6.75 mm (13.50 mm dia), leaving
#   1.25 mm radial meat inside an 11.0 mm flange ID (5.50 mm radius) and
#   0.50 mm radial meat inside a 12.5 mm flange ID (6.25 mm radius). Adjust
#   FLANGE_BOLT_CIRCLE_DIA or print clearances to suit your filament and nozzle.
# ==============================================================================

import math
import FreeCAD as App
import Part

DOC_NAME = "HTD3M_Timing_Pulley_And_Flanges"
doc = App.ActiveDocument
if doc is None:
    try:
        doc = App.getDocument(DOC_NAME)
    except NameError:
        doc = App.newDocument(DOC_NAME)

# ==============================================================================
# HTD 3M PULLEY & SINGLE PRINTABLE FLANGE PARAMETERS (mm)
# ==============================================================================
PITCH = 3.0                        # HTD 3M pitch (mm)
PLD = 0.76                         # HTD 3M pitch line differential: OD = PD - 0.76 mm
TOOTH_DEPTH = 1.22                 # HTD 3M groove depth below OD (mm)
TOOTH_GROOVE_W = 1.98              # Nominal groove width at pitch line (mm)

BORE_OPTIONS = [5.0, 6.0, 6.35, 8.0, 10.0]
BELT_WIDTH_OPTIONS = [6.0, 9.0, 10.0, 12.0, 15.0, 20.0, 25.0]
MIN_TEETH = 10
MAX_TEETH = 84

INTERACTIVE_DIALOGS = True         # Prompt via Qt dialog (GUI) or numbered console prompt
PRINT_ORIENTATION = True           # Flip parts so print-bed faces sit flat on Z = 0

DEFAULT_TEETH = 26
MIN_SAFE_ROOT_TO_BORE_WALL_MM = 1.0  # Warn below 1.0 mm; error & abort at <= 0.0 mm
DEFAULT_BORE = 8.0
DEFAULT_BELT_WIDTH = 15.0

BELT_SIDE_CLEARANCE = 1.0          # +1.0 mm clearance per side (+2.0 mm total face width)
HUB_HEIGHT = 8.5                   # Cylindrical hub barrel height above 45-deg transition (mm)
HUB_WALL_MIN = 4.2                 # Minimum radial wall around bore for 2x M3 set screws

# Built-in hub flange & single printable flange dimensions (mm)
FLANGE_THICK = 2.2                 # Base flange thickness (mm)
FLANGE_ID_SMALL_BORE = 11.0        # Flange ID for shaft bores <= 8.0 mm
FLANGE_ID_10MM_BORE = 12.5         # Flange ID for 10.0 mm bore (SFU1604/5 screw ends)
FLANGE_FIT_CLEARANCE = -0.02        # Radial clearance between boss OD and flange ID
FLANGE_LIP_OVERHANG = 2.2          # Radial overhang past pulley OD to retain belt
EDGE_RADIUS = 0.60                 # Small edge radius to break sharp edges (mm)

# Enlarged bolt circle so M2 flat-head countersinks retain meat inside flange ID
FLANGE_BOLT_CIRCLE_DIA = 17.5      # 17.5 mm BCD (8.75 mm radius)
MIN_ROOT_WALL_MM = 1.0             # At least 1.0 mm radial wall from pulley root circle to pilot hole

# Extra extension height when bolt circle cannot fit inside tooth roots (glue mode)
GLUE_LIP_EXTRA_HEIGHT = 2.0        # Extra axial extension beyond flange_thick for glue joint (mm)

# Dual M3 radial set-screws in hub (90 deg apart, self-forming 60% thread pilot)
SET_SCREW_PILOT_DIA = 2.75         # ~60% thread engagement for M3 x 0.5

# 3x M2 flange attachment holes (60% thread engagement: 2.0 - 0.60 * 1.29904 * 0.40 = 1.69 mm)
M2_NOMINAL = 2.0
M2_PITCH = 0.40
THREAD_ENGAGEMENT = 0.60
M2_PILOT_DIA = round(M2_NOMINAL - THREAD_ENGAGEMENT * (1.29904 * M2_PITCH), 2)  # 1.69 mm
M2_CLEARANCE_DIA = 2.20            # Clearance hole in printable flange
M2_FLATHEAD_HEAD_DIA = 4.0         # M2 flat-head screw head diameter (mm)
M2_FLATHEAD_DEPTH = 1.20           # 90-deg countersink depth for M2 flat-head screw (mm)


def get_flange_and_boss_dims(bore_dia):
    """Return (flange_id, boss_od) sized cleanly to the selected shaft bore."""
    if bore_dia >= 10.0:
        flange_id = FLANGE_ID_10MM_BORE
    else:
        flange_id = FLANGE_ID_SMALL_BORE
    boss_od = flange_id - 2.0 * FLANGE_FIT_CLEARANCE
    return flange_id, boss_od


def select_from_list(title, prompt, options, default_value, formatter=str):
    default_idx = options.index(default_value) if default_value in options else 0
    if not INTERACTIVE_DIALOGS:
        return options[default_idx]

    if App.GuiUp:
        qt = None
        for mod_name in ("PySide", "PySide2", "PySide6"):
            try:
                m = __import__(mod_name, fromlist=["QtWidgets"])
                qt = getattr(m, "QtWidgets", None)
                if qt is not None:
                    break
            except ImportError:
                continue

        if qt is not None:
            parent = None
            try:
                import FreeCADGui as Gui
                parent = Gui.getMainWindow()
            except Exception:
                parent = None

            labels = [formatter(x) for x in options]
            chosen, ok = qt.QInputDialog.getItem(
                parent, title, prompt, labels, default_idx, False
            )
            if ok and chosen in labels:
                return options[labels.index(chosen)]
            return options[default_idx]

    labels = [formatter(x) for x in options]
    print(f"\n{title} — {prompt}")
    for i, lbl in enumerate(labels, start=1):
        tag = " (default)" if (i - 1) == default_idx else ""
        print(f"  {i}) {lbl}{tag}")
    try:
        raw = input(f"Select 1-{len(options)} (Enter for default): ").strip()
    except EOFError:
        return options[default_idx]
    if raw.isdigit():
        idx = int(raw) - 1
        if 0 <= idx < len(options):
            return options[idx]
    return options[default_idx]


TEETH = select_from_list(
    "HTD 3M Tooth Count",
    f"Select number of teeth ({MIN_TEETH}–{MAX_TEETH}):",
    list(range(MIN_TEETH, MAX_TEETH + 1)),
    DEFAULT_TEETH,
    formatter=lambda t: f"{t}T  (PD = {t * PITCH / math.pi:.2f} mm, OD = {t * PITCH / math.pi - PLD:.2f} mm)",
)

BORE_DIA = select_from_list(
    "HTD 3M Shaft Bore",
    "Select shaft bore diameter:",
    BORE_OPTIONS,
    DEFAULT_BORE,
    formatter=lambda b: f"{b:g} mm",
)

BELT_WIDTH = select_from_list(
    "HTD 3M Belt Width",
    "Select belt width:",
    BELT_WIDTH_OPTIONS,
    DEFAULT_BELT_WIDTH,
    formatter=lambda w: f"{w:g} mm belt  (toothed face = {w + 2.0 * BELT_SIDE_CLEARANCE:g} mm)",
)


def upsert_feature(doc_obj, name, shape, label):
    obj = doc_obj.getObject(name)
    if obj is None:
        obj = doc_obj.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = label
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.Visibility = True
    return obj


def safe_fillet_edges(shape, edges, radius):
    """Apply `radius` fillet to `edges` one-by-one so any tight edge is safely skipped."""
    cur = shape
    for e in edges:
        try:
            nxt = cur.makeFillet(radius, [e])
            if nxt and not nxt.isNull():
                cur = nxt
        except Exception:
            continue
    return cur


def flip_z_to_bed(shape, z_min_current, z_max_current):
    """Flip shape upside-down around X (180 deg) so top moves to bottom, then seat on Z = 0."""
    flipped = shape.copy()
    flipped.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0), 180.0)
    flipped.translate(App.Vector(0.0, 0.0, z_max_current))
    return flipped


def build_htd3m_tooth_cutter(od, face_width):
    """Create a single curvilinear HTD 3M tooth-space cutter along the +X axis."""
    r_outer = od * 0.5
    r_root = r_outer - TOOTH_DEPTH
    half_w = TOOTH_GROOVE_W * 0.5
    fillet_r = 0.35

    x_in = r_root
    x_out = r_outer + 0.4
    p1 = App.Vector(x_out, -(half_w + fillet_r), 0.0)
    p2 = App.Vector(x_in + half_w * 0.65, -half_w, 0.0)
    p3 = App.Vector(x_in, 0.0, 0.0)
    p4 = App.Vector(x_in + half_w * 0.65, half_w, 0.0)
    p5 = App.Vector(x_out, (half_w + fillet_r), 0.0)

    arc_bottom = Part.Arc(p2, p3, p4).toShape()
    seg_low = Part.makeLine(p1, p2)
    seg_high = Part.makeLine(p4, p5)
    seg_close = Part.makeLine(p5, p1)

    wire = Part.Wire([seg_low, arc_bottom, seg_high, seg_close])
    face = Part.Face(wire)
    cutter = face.extrude(App.Vector(0.0, 0.0, face_width + 2.0))
    cutter.translate(App.Vector(0.0, 0.0, -1.0))
    return cutter


def build_htd3m_pulley_and_flange(teeth, bore_dia, belt_width):
    pd = (teeth * PITCH) / math.pi
    od = pd - PLD
    root_dia = od - 2.0 * TOOTH_DEPTH
    r_root = root_dia * 0.5
    face_width = belt_width + 2.0 * BELT_SIDE_CLEARANCE

    # Hub OD sized so dual M3 set screws always have adequate wall around bore
    min_hub_for_setscrew = bore_dia + 2.0 * HUB_WALL_MIN
    hub_od = max(min_hub_for_setscrew, od - 1.0)
    built_in_flange_od = max(od + 2.0 * FLANGE_LIP_OVERHANG, hub_od + 4.0)

    # Check M2 pilot hole outer radius against pulley root radius (>= 1.0 mm wall)
    bolt_circle_r = FLANGE_BOLT_CIRCLE_DIA * 0.5
    r_pilot_outer = bolt_circle_r + (M2_PILOT_DIA * 0.5)
    root_wall_actual = r_root - r_pilot_outer
    has_axial_holes = root_wall_actual >= MIN_ROOT_WALL_MM

    # Flange ID & matching boss OD scaled by shaft bore
    flange_id, boss_od = get_flange_and_boss_dims(bore_dia)
    inner_head_meat = (bolt_circle_r - M2_FLATHEAD_HEAD_DIA * 0.5) - (flange_id * 0.5)
    flange_thick = max(FLANGE_THICK, M2_FLATHEAD_DEPTH + 0.8) if has_axial_holes else FLANGE_THICK
    boss_height = flange_thick if has_axial_holes else (flange_thick + GLUE_LIP_EXTRA_HEIGHT)
    z_bot = -boss_height

    # Check radial wall between tooth root circle and shaft bore
    root_to_bore_wall = (root_dia - bore_dia) * 0.5
    if root_to_bore_wall <= 0.0:
        min_viable_t = math.ceil(math.pi * (bore_dia + PLD + 2.0 * TOOTH_DEPTH + 1.0) / PITCH)
        err_msg = (
            f"Cannot build {teeth}T HTD 3M pulley with {bore_dia:g} mm bore: tooth root diameter "
            f"({root_dia:.2f} mm) is <= bore ({bore_dia:g} mm), leaving {root_to_bore_wall:.2f} mm radial "
            f"wall so grooves cut into/through the bore. Use at least {min_viable_t}T for a {bore_dia:g} mm "
            f"bore (common with NEMA 23 + SFU1604/5 screw ends), or select a smaller bore."
        )
        print(f"  [ERROR] {err_msg}")
        if App.GuiUp:
            for mod_name in ("PySide", "PySide2", "PySide6"):
                try:
                    m = __import__(mod_name, fromlist=["QtWidgets"])
                    qt = getattr(m, "QtWidgets", None)
                    if qt is not None:
                        qt.QMessageBox.critical(None, "HTD 3M Geometry Error", err_msg)
                        break
                except ImportError:
                    continue
        return None

    if root_to_bore_wall < MIN_SAFE_ROOT_TO_BORE_WALL_MM:
        warn_msg = (
            f"Root-to-bore radial wall is {root_to_bore_wall:.2f} mm (< {MIN_SAFE_ROOT_TO_BORE_WALL_MM:.2f} mm) "
            f"at {teeth}T with {bore_dia:g} mm bore (root_dia={root_dia:.2f} mm). Thin walls under tooth "
            f"roots are prone to cracking/delamination under NEMA 23 + SFU1604/5 loads; 16T+ (18T-20T+ preferred) "
            f"is recommended."
        )
        print(f"  [WARNING] {warn_msg}")
        if App.GuiUp:
            for mod_name in ("PySide", "PySide2", "PySide6"):
                try:
                    m = __import__(mod_name, fromlist=["QtWidgets"])
                    qt = getattr(m, "QtWidgets", None)
                    if qt is not None:
                        qt.QMessageBox.warning(None, "HTD 3M Thin Wall Warning", warn_msg)
                        break
                except ImportError:
                    continue

    # Warn if boss wall over bore is thin
    boss_wall = (boss_od - bore_dia) * 0.5
    if boss_wall < 1.0:
        print(
            f"  [WARNING] Boss radial wall over bore is {boss_wall:.2f} mm "
            f"(boss_od={boss_od:.2f} mm, bore={bore_dia:g} mm)."
        )

    # 1) Toothed section (Z = 0 .. face_width)
    pulley = Part.makeCylinder(od * 0.5, face_width, App.Vector(0.0, 0.0, 0.0))
    base_cutter = build_htd3m_tooth_cutter(od, face_width)
    tooth_tools = []
    for i in range(teeth):
        ang = (360.0 / teeth) * i
        c = base_cutter.copy()
        c.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), ang)
        tooth_tools.append(c)
    pulley = pulley.cut(Part.makeCompound(tooth_tools))

    # 2) Built-in flange on hub side (Z = face_width .. face_width + FLANGE_THICK)
    builtin_flange = Part.makeCylinder(
        built_in_flange_od * 0.5,
        FLANGE_THICK,
        App.Vector(0.0, 0.0, face_width),
    )
    flange_rim_edges = [
        e for e in builtin_flange.Edges
        if abs(e.BoundBox.XMax - e.BoundBox.XMin - built_in_flange_od) < 0.2
        and abs(e.BoundBox.ZMax - (face_width + FLANGE_THICK)) < 0.05
    ]
    builtin_flange = safe_fillet_edges(builtin_flange, flange_rim_edges, EDGE_RADIUS)
    pulley = pulley.fuse(builtin_flange)

    # 3) 45-degree transition from built-in flange up to hub barrel
    r_flange = built_in_flange_od * 0.5
    r_hub = hub_od * 0.5
    ramp_z0 = face_width + FLANGE_THICK
    ramp_h = max(0.0, r_flange - r_hub)
    if ramp_h > 0.05 and r_flange > (r_hub + 0.05):
        ramp_cone = Part.makeCone(r_flange, r_hub, ramp_h, App.Vector(0.0, 0.0, ramp_z0))
        pulley = pulley.fuse(ramp_cone)
        hub_z0 = ramp_z0 + ramp_h
    else:
        hub_z0 = ramp_z0

    # 4) Hub barrel above 45-degree transition
    hub_barrel = Part.makeCylinder(r_hub, HUB_HEIGHT, App.Vector(0.0, 0.0, hub_z0))
    pulley = pulley.fuse(hub_barrel)

    # 5) Mounting boss sized to flange ID and thickness (boss_height)
    boss_solid = Part.makeCylinder(boss_od * 0.5, boss_height, App.Vector(0.0, 0.0, z_bot))
    pulley = pulley.fuse(boss_solid)

    # 6) Through shaft bore
    z_top = hub_z0 + HUB_HEIGHT
    bore_cyl = Part.makeCylinder(bore_dia * 0.5, (z_top - z_bot) + 4.0, App.Vector(0.0, 0.0, z_bot - 2.0))
    pulley = pulley.cut(bore_cyl)

    # 7) Two M3 radial set-screw pilot holes in hub (90 deg apart, 60% thread engagement = 2.75 mm)
    set_z = hub_z0 + HUB_HEIGHT * 0.5
    for ang in (0.0, 90.0):
        set_cyl = Part.makeCylinder(SET_SCREW_PILOT_DIA * 0.5, built_in_flange_od * 0.6)
        set_cyl.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 1.0, 0.0), 90.0)
        set_cyl.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), ang)
        set_cyl.translate(App.Vector(0.0, 0.0, set_z))
        pulley = pulley.cut(set_cyl)

    # 8) Three axial M2 through-holes (1.69 mm pilot = 60% thread engagement) on bolt circle
    hole_angles_deg = [0.0, 120.0, 240.0]
    if has_axial_holes:
        ax_tools = []
        for ang in hole_angles_deg:
            rad = math.radians(ang)
            hx = bolt_circle_r * math.cos(rad)
            hy = bolt_circle_r * math.sin(rad)
            ax_tools.append(
                Part.makeCylinder(M2_PILOT_DIA * 0.5, (face_width + abs(z_bot)) + 4.0, App.Vector(hx, hy, z_bot - 2.0))
            )
        pulley = pulley.cut(Part.makeCompound(ax_tools))

    # Orient pulley print-side down on Z = 0
    if PRINT_ORIENTATION:
        pulley = flip_z_to_bed(pulley, z_bot, z_top)
    else:
        pulley.translate(App.Vector(0.0, 0.0, -z_bot))

    # 9) Single printable flange: bore-matched ID, enlarged BCD, radius on belt-riding side
    flange_od = max(od + 2.0 * FLANGE_LIP_OVERHANG, FLANGE_BOLT_CIRCLE_DIA + M2_FLATHEAD_HEAD_DIA + 3.0)

    flange = Part.makeCylinder(flange_od * 0.5, flange_thick, App.Vector(0.0, 0.0, 0.0))
    flange = flange.cut(Part.makeCylinder(flange_id * 0.5, flange_thick + 4.0, App.Vector(0.0, 0.0, -2.0)))

    # Fillet Z = 0 edges before flipping so that after Z flip they face +Z (belt-riding side)
    target_z = 0.0 if PRINT_ORIENTATION else flange_thick
    belt_side_edges = [
        e for e in flange.Edges
        if abs(e.BoundBox.ZMin - target_z) < 0.05 and abs(e.BoundBox.ZMax - target_z) < 0.05
    ]
    flange = safe_fillet_edges(flange, belt_side_edges, EDGE_RADIUS)

    if has_axial_holes:
        cs_depth = min(M2_FLATHEAD_DEPTH, flange_thick - 0.5)
        for ang in hole_angles_deg:
            rad = math.radians(ang)
            hx = bolt_circle_r * math.cos(rad)
            hy = bolt_circle_r * math.sin(rad)

            thru = Part.makeCylinder(
                M2_CLEARANCE_DIA * 0.5,
                flange_thick + 4.0,
                App.Vector(hx, hy, -2.0),
            )
            csk_z0 = 0.0 if PRINT_ORIENTATION else (flange_thick - cs_depth)
            csk_r1 = M2_FLATHEAD_HEAD_DIA * 0.5 if PRINT_ORIENTATION else (M2_CLEARANCE_DIA * 0.5)
            csk_r2 = M2_CLEARANCE_DIA * 0.5 if PRINT_ORIENTATION else (M2_FLATHEAD_HEAD_DIA * 0.5)
            csk = Part.makeCone(
                csk_r1,
                csk_r2,
                cs_depth + 0.05,
                App.Vector(hx, hy, csk_z0),
            )
            flange = flange.cut(thru).cut(csk)

    if PRINT_ORIENTATION:
        flange = flip_z_to_bed(flange, 0.0, flange_thick)

    flange.translate(App.Vector(flange_od + 14.0, 0.0, 0.0))

    base_label = f"HTD3M_{teeth}T_B{bore_dia:g}_W{belt_width:g}"
    p_obj = upsert_feature(doc, "Pulley_HTD3M", pulley, f"{base_label}_Pulley")
    f_obj = upsert_feature(doc, "Flange_Printable", flange, f"{base_label}_Flange_Printable")

    print(f"\nBuilt {base_label} (PRINT_ORIENTATION={PRINT_ORIENTATION}):")
    print(f"  PD = {pd:.2f} mm | OD = {od:.2f} mm | Min (Root) Dia = {root_dia:.2f} mm | Toothed Face = {face_width:.2f} mm")
    print(
        f"  Built-in Hub Flange OD = {built_in_flange_od:.2f} mm | 45-deg Ramp Height = {ramp_h:.2f} mm | "
        f"Hub OD = {hub_od:.2f} mm | Edge Radius = {EDGE_RADIUS:.2f} mm"
    )
    print(
        f"  Flange Boss: OD = {boss_od:.2f} mm (fits {flange_id:.2f} mm ID), Height = {boss_height:.2f} mm "
        f"| Flange Thick = {flange_thick:.2f} mm"
    )
    if has_axial_holes:
        print(
            f"  Bolted Mode: BCD = {FLANGE_BOLT_CIRCLE_DIA:.2f} mm | Inner Head Meat = {inner_head_meat:.2f} mm "
            f"| Root-to-Pilot Wall = {root_wall_actual:.2f} mm (>= {MIN_ROOT_WALL_MM:.2f} mm min) "
            f"| 3x M2 Pilot = {M2_PILOT_DIA:.2f} mm (60% thread)"
        )
    else:
        print(
            f"  Glue-Mount Boss Mode: Root-to-Pilot Wall = {root_wall_actual:.2f} mm (< {MIN_ROOT_WALL_MM:.2f} mm min "
            f"at {FLANGE_BOLT_CIRCLE_DIA:.2f} mm BCD) | Boss OD = {boss_od:.2f} mm, Height = {boss_height:.2f} mm"
        )

    return p_obj, f_obj


res = build_htd3m_pulley_and_flange(TEETH, BORE_DIA, BELT_WIDTH)
if res is not None:
    doc.recompute()

if App.GuiUp:
    import FreeCADGui as Gui
    try:
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:
        pass


