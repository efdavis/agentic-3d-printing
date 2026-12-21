"""Build a Bambu Studio project (.3mf) for the level 7 feeder: body + crown cap on one X2D plate.

    python3 feeder_x2d_project.py TEMPLATE.3mf BUILD_DIR OUT.3mf [SCALE ...]
    e.g. python3 feeder_x2d_project.py thread_coupon_v2.3mf build_L7_clr030 feeder_L7_clr030_x2d.3mf
         python3 feeder_x2d_project.py thread_coupon_v2.3mf build_L7_clr030 both.3mf 1.0 1.28

Each SCALE (default one plate at 1.0) gets its own plate with body + cap scaled uniformly
(2026-12-21, Eric: "one plate with the current size and then another plate with 128").
Scaling also scales the thread clearance (0.30 -> 0.38 mm at 1.28; the coupon showed
0.30-0.50 all snug).

TEMPLATE is a Studio-saved X2D project (thread_coupon_v2.3mf: X2D 0.4, Textured PEI, translucent
PETG in filament slot 1, "0.12mm High Quality @BBL X2D", 5 mm outer brim). Its printer, filament
and process settings are kept; its objects are replaced by BUILD_DIR/body_L7_clr*.stl and
BUILD_DIR/cap_L7.stl, each dropped onto the plate in the orientation the build scripts export.

Settings, and why:
  * 0.12 mm layers for the whole plate: the thread clearance was chosen on a coupon printed at
    0.12 mm (2026-12-18, 0.30 ring: screws on easily, no wobble), so the threads print the same way.
  * 4 walls, 25% gyroid (PLAN said ~3 walls / 15%): the old feeder broke while hanging; the cord
    lugs are solid blocks, so more walls and infill put more plastic where the load goes.
  * Tree supports FROM THE PLATE ONLY, under faces flatter than 20 deg (the 0.12 HQ default), on
    both parts, 2-layer (0.24 mm) gap so PETG supports snap off. Needed for: the perch pegs, which
    stick out at ~12 deg (Studio flags them as a "floating cantilever"), and the cap's flat crown
    ledge (~5-7 mm wide) round the thread plug, 8.75 mm above the plate. "Plate only" keeps
    supports out of the seed cavity and the port tunnels; 20 deg keeps them off the 37-45 deg
    thread flanks and the 45 deg chamfers. (PLAN: "pegs each take one small external tree".)
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import trimesh

PROCESS = {'wall_loops': '4', 'sparse_infill_density': '25%', 'enable_support': '1',
           'support_type': 'tree(auto)', 'support_on_build_plate_only': '1',
           'support_threshold_angle': '20', 'support_top_z_distance': '0.24'}
CAP_OVERRIDES: dict[str, str] = {}   # per-object keys, written as object metadata in model_settings
BED = 256.0          # X2D plate is 256 x 256 (main nozzle), 261 tall
PLATE_STRIDE = BED * 1.2   # Studio lays plates out on a grid, one bed + 1/5 gap apart
GAP = 15.0           # between body and cap on a plate

NS = ('<model unit="millimeter" xml:lang="en-US" '
      'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">')
REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"


def mesh_xml(m: trimesh.Trimesh) -> str:
    v = '\n'.join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in m.vertices)
    t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'   <mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n   </mesh>'


def plate_origin(i: int, n: int) -> tuple[float, float]:
    cols = int(np.ceil(np.sqrt(n) - 1e-9))
    return (i % cols) * PLATE_STRIDE, -(i // cols) * PLATE_STRIDE


def main(tpl_path: Path, build_dir: Path, out: Path, scales: tuple[float, ...] = (1.0,)):
    with zipfile.ZipFile(tpl_path) as z:
        files = {i.filename: z.read(i.filename) for i in z.infolist()}
    for k in [k for k in files if k.startswith('3D/Objects/')] + ['Metadata/plate_1.json']:
        files.pop(k, None)
    for i in range(2, len(scales) + 1):          # thumbnails: Studio redraws them on save
        for stem in ('plate_', 'plate_no_light_', 'top_', 'pick_'):
            if f'Metadata/{stem}1.png' in files:
                files[f'Metadata/{stem}{i}.png'] = files[f'Metadata/{stem}1.png']

    body_stl = sorted(build_dir.glob('body_L7_clr*.stl'))
    assert len(body_stl) == 1, body_stl
    parts = [('body', f'feeder body ({body_stl[0].stem[-6:]})', body_stl[0], {}),
             ('cap', 'feeder cap', build_dir / 'cap_L7.stl', CAP_OVERRIDES)]
    meshes = {key: trimesh.load(stl) for key, _, stl, _ in parts}
    for key, m in meshes.items():
        assert m.is_watertight and len(m.split(only_watertight=False)) == 1, f'{key}: not one closed body'
    objects = []                                  # (plate, key, name, mesh, overrides, x, y)
    for i, sc in enumerate(scales):
        ox, oy = plate_origin(i, len(scales))
        sized = {}
        for key, oname, stl, ov in parts:
            m = meshes[key].copy()
            m.apply_scale(sc)
            sized[key] = (oname + (f' {sc * 100:.0f}%' if len(scales) > 1 or sc != 1.0 else ''), m, ov)
        wb = sized['body'][1].extents[0]; wc = sized['cap'][1].extents[0]
        x0 = (BED - (wb + GAP + wc)) / 2           # body left, cap right, centred on the bed
        pos = {'body': x0 + wb / 2, 'cap': x0 + wb + GAP + wc / 2}
        for key in ('body', 'cap'):
            oname, m, ov = sized[key]
            objects.append((i, key, oname, m, ov, ox + pos[key], oy + BED / 2))

    top_tpl = files['3D/3dmodel.model'].decode()
    header = top_tpl[:top_tpl.index('<resources>')]
    header = re.sub(r'(<metadata name="DesignerUserId">)[^<]*', r'\1', header)  # no account id
    ms_tpl = files['Metadata/model_settings.config'].decode()
    plate_meta = re.search(r'<plate>(.*?)<model_instance>', ms_tpl, re.S).group(1)

    res, items, rels, ms_objs, asm, cuts = [], [], [], [], [], []
    insts = [[] for _ in scales]
    nid = 0
    for k, (plate, key, oname, m, overrides, px, py) in enumerate(objects, start=1):
        stl = parts[0][2] if key == 'body' else parts[1][2]
        lo, hi = m.bounds
        size = hi - lo
        ox, oy = plate_origin(plate, len(scales))
        assert size[2] <= 256 and all(0 <= c - o - s / 2 and c - o + s / 2 <= BED
                                      for c, o, s in zip((px, py), (ox, oy), size[:2])), oname
        c = (lo + hi) / 2
        m = trimesh.Trimesh(m.vertices - c, m.faces, process=False)
        nid += 1
        part_id = nid
        sub = (f'  <object id="{part_id}" p:UUID="{k:04x}0000-81cb-4c03-9d28-80fed5dfa1dc" '
               f'type="model">\n{mesh_xml(m)}\n  </object>')
        nid += 1
        oid = nid
        files[f'3D/Objects/object_{k}.model'] = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n{NS}\n'
            f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            + sub + '\n </resources>\n <build/>\n</model>\n').encode()
        res.append(f'  <object id="{oid}" p:UUID="{k:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
                   f'   <components>\n    <component p:path="/3D/Objects/object_{k}.model" '
                   f'objectid="{part_id}" p:UUID="{k:04x}0000-b206-40ff-9872-83e8017abed1" '
                   f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>')
        tf = f'1 0 0 0 1 0 0 0 1 {px} {py} {size[2] / 2:.6f}'      # sits on the plate (z = 0)
        items.append(f'  <item objectid="{oid}" p:UUID="{oid:08x}-b1ec-4553-aec9-835e5b724bb4" '
                     f'transform="{tf}" printable="1"/>')
        rels.append(f' <Relationship Target="/3D/Objects/object_{k}.model" Id="rel-{k}" Type="{REL}"/>')
        extra = ''.join(f'    <metadata key="{a}" value="{b}"/>\n' for a, b in overrides.items())
        ms_objs.append(f'''  <object id="{oid}">
    <metadata key="name" value="{oname}"/>
    <metadata key="extruder" value="1"/>
{extra}    <metadata face_count="{len(m.faces)}"/>
    <part id="{part_id}" subtype="normal_part">
      <metadata key="name" value="{oname}"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="source_file" value="{stl.name}"/>
      <metadata key="source_object_id" value="0"/>
      <metadata key="source_volume_id" value="0"/>
      <metadata key="source_offset_x" value="0"/>
      <metadata key="source_offset_y" value="0"/>
      <metadata key="source_offset_z" value="0"/>
      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
  </object>''')
        insts[plate].append(f'''    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{100 + 20 * k}"/>
    </model_instance>''')
        asm.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tf}" offset="0 0 0" />')
        asm.append(f'   <assemble_item object_id="{oid}" volume_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" />')
        cuts.append(f' <object id="{k}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>')
        print(f'  plate {plate + 1}: {oname:26s} {size.round(1)} mm, {len(m.faces)} faces, '
              f'at ({px - ox:.1f}, {py - oy:.1f}), overrides {overrides}')

    files['3D/3dmodel.model'] = (header + '<resources>\n' + '\n'.join(res) + '\n </resources>\n'
                                 ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
                                 + '\n'.join(items) + '\n </build>\n</model>\n').encode()
    files['3D/_rels/3dmodel.model.rels'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        + '\n'.join(rels) + '\n</Relationships>').encode()
    plates = []
    for i, ins in enumerate(insts, start=1):
        meta = re.sub(r'(key="plater_id" value=")\d+', rf'\g<1>{i}', plate_meta)
        meta = re.sub(r'(_)1(\.png")', rf'\g<1>{i}\2', meta)
        plates.append('\n  <plate>' + meta + '\n'.join(ins).lstrip() + '\n  </plate>')
    files['Metadata/model_settings.config'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(ms_objs)
        + ''.join(plates) + '\n  <assemble>\n'
        + '\n'.join(asm) + '\n  </assemble>\n</config>\n').encode()
    if 'Metadata/filament_sequence.json' in files:
        seq = json.loads(files['Metadata/filament_sequence.json'])
        for i in range(2, len(scales) + 1):
            seq.setdefault(f'plate_{i}', seq.get('plate_1', {}))
        files['Metadata/filament_sequence.json'] = json.dumps(seq).encode()
    files['Metadata/cut_information.xml'] = (
        '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + '\n'.join(cuts) + '\n</objects>\n').encode()

    cfg = json.loads(files['Metadata/project_settings.config'])
    assert cfg['printer_settings_id'].startswith('Bambu Lab X2D'), cfg['printer_settings_id']
    assert cfg['layer_height'] == '0.12', cfg['layer_height']
    for key, val in PROCESS.items():
        assert key in cfg, key
        cfg[key] = val
    diffs = cfg['different_settings_to_system']
    changed = set(filter(None, diffs[0].split(';'))) | set(PROCESS)
    diffs[0] = ';'.join(sorted(changed))
    files['Metadata/project_settings.config'] = json.dumps(cfg, indent=4).encode()

    out.unlink(missing_ok=True)
    order = ['[Content_Types].xml', '_rels/.rels'] + [n for n in files if n not in
                                                      ('[Content_Types].xml', '_rels/.rels')]
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in order:
            z.writestr(n, files[n])
    print('wrote', out, f'{out.stat().st_size / 1e6:.1f} MB')


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]),
         tuple(float(a) for a in sys.argv[4:]) or (1.0,))
