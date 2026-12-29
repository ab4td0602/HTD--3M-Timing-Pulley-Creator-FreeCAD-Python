HTD 3M Timing Pulley & Flanges Generator (HTD_3M_Timing_Pulley_opt_hub_opt_flange.py)
A parametric FreeCAD Python script that generates an HTD 3M timing belt pulley (Pulley_HTD3M) and a matching split/captive printable flange (Flange_Printable) for prototyping, test-fitting, and shop/motion projects.

Designed around a practical split-flange workflow so you can slip a belt onto the pulley, capture the outer flange, and 3D print test parts quickly before committing to machined metal hardware.

Quick Start
Open FreeCAD and load or run HTD3M_Timing_Pulley_And_Flanges.py (from the Macro dialog or Python console).

With INTERACTIVE_DIALOGS = True, respond to the prompts for:

Tooth count (10T–92T, default 44T)

Shaft bore (4.7625, 5.0, 6.0, 6.35, 7.9375, 8.0, 9.525, 10.0, 12.0, 12.7, 14.0,
    15.0, 15.875, 16.0, 17.0, 18.0, 19.0, 19.05, 20.0, 22.0, 22.225, 24.0,
    25.0, 25.2, 25.4, 28.0, 28.575, 30.0 )

Shaft type ( round shaft, D shaft, Keyed shaft)     

Belt width (6.0 mm to 25.0 mm, default 15.0 mm; toothed face adds +1.0 mm per side)

Inspect Pulley_HTD3M and Flange_Printable in the document, then export meshes (.stl / .step) for slicing and 3D printing.

Key Design Details
HTD 3M Geometry: Uses a 3.0 mm pitch, 0.76 mm pitch line differential (OD = PD - 0.76 mm), 1.22 mm groove depth, and 1.98 mm nominal pitch-line groove width.

Print-Ready Orientation (PRINT_ORIENTATION = True): Both parts are oriented to sit with their broad print-bed faces flush on Z = 0, placing the flange edge radius on the belt-riding side away from the bed and opening M2 countersinks on the outer screw-head face.

Bolted vs. Glue-Boss Transition (22T Threshold):

22T and above (Bolted Mode): When there is at least a 1.00 mm radial wall between the 14.0 mm BCD (3× M2, 1.69 mm pilot for 60% thread engagement) and the pulley's tooth root circle, axial M2 pilot holes and matching countersunk flange holes are generated.

10T–21T (Glue-Mount Boss Mode): When root-to-pilot wall clearance is below 1.00 mm, axial M2 holes are omitted and the pulley provides a 10.70 mm OD mounting boss (extended by 2.0 mm extra height) to locate inside the fixed 11.0 mm ID flange (0.15 mm radial clearance).

Hub Retention: Includes dual M3 radial set-screw pilots (2.75 mm for 60% thread engagement, 90° apart) in the hub barrel, sized with a minimum radial wall around the shaft bore.

Practical Limits & Caveats
Recommended Tooth Count: Aim for 14T–92T for reasonable belt bending life and wall strength. Very low tooth counts (10T–13T)—especially paired with larger bores like 6.35 mm or 8.0 mm—can produce thin or cut-through walls between the bore and tooth roots; the script prints a warning when root-to-bore radial wall drops below 1.00 mm.

Bolt & Flange Clearance: At a 14.0 mm BCD, a 4.0 mm M2 flat-head screw head sits close to/slightly overlaps the inner edge of the 11.0 mm flange ID. Test-fit and adjust constants at the top of the script for your printer, nozzle, and filament shrinkage.

Prototyping Use: Printed parts are intended for test-fitting, ratios, and light-duty/shop prototyping. Verify fits, clearances, fastening, and mechanical loads empirically before putting any assembly into service.

Customizing Parameters
Edit the configuration constants near the top of HTD_3M_Timing_Pulley_opt_hub_opt_flange.py:

INTERACTIVE_DIALOGS — Set True for prompts or False to build directly from DEFAULT_TEETH, DEFAULT_BORE, and DEFAULT_BELT_WIDTH.

PRINT_ORIENTATION — Set True for bed-down printing orientation on Z = 0.

BORE_OPTIONS, BELT_WIDTH_OPTIONS, FLANGE_ID, FLANGE_BOLT_CIRCLE_DIA, EDGE_RADIUS, and FLANGE_FIT_CLEARANCE — Tune hole sizes, fit clearances, and edge radii to match your hardware and print tolerances.

License
Released under the MIT License. See the header in HTD3M_Timing_Pulley_And_Flanges.py (or the repository LICENSE file) for full terms.
