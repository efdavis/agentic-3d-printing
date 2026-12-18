"""Build a Bambu Studio project (.3mf) for the level 7 feeder: body + crown cap on one X2D plate.

    python3 feeder_x2d_project.py TEMPLATE.3mf BUILD_DIR OUT.3mf
    e.g. python3 feeder_x2d_project.py thread_coupon_v2.3mf build_L7_clr030 feeder_L7_clr030_x2d.3mf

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
PLATE_POS = {'body': (110.0, 128.0), 'cap': (205.0, 128.0)}   # X2D plate is 256 x 256

NS = ('<model unit="millimeter" xml:lang="en-US" '
      'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">')
REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"


def mesh_xml(m: trimesh.Trimesh) -> str:
    v = '\n'.join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in m.vertices)
    t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'   <mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n   </mesh>'


def main(tpl_path: Path, build_dir: Path, out: Path):
    with zipfile.ZipFile(tpl_path) as z:
        files = {i.filename: z.read(i.filename) for i in z.infolist()}
    for k in [k for k in files if k.startswith('3D/Objects/')] + ['Metadata/plate_1.json']:
        files.pop(k, None)

    body_stl = sorted(build_dir.glob('body_L7_clr*.stl'))
    assert len(body_stl) == 1, body_stl
    objects = [('body', f'feeder body ({body_stl[0].stem[-6:]})', body_stl[0], {}),
               ('cap', 'feeder cap', build_dir / 'cap_L7.stl', CAP_OVERRIDES)]

    top_tpl = files['3D/3dmodel.model'].decode()
    header = top_tpl[:top_tpl.index('<resources>')]
    header = re.sub(r'(<metadata name="DesignerUserId">)[^<]*', r'\1', header)  # no account id
    ms_tpl = files['Metadata/model_settings.config'].decode()
    plate_meta = re.search(r'<plate>(.*?)<model_instance>', ms_tpl, re.S).group(1)

    res, items, rels, ms_objs, insts, asm, cuts = [], [], [], [], [], [], []
    nid = 0
    for k, (key, oname, stl, overrides) in enumerate(objects, start=1):
        m = trimesh.load(stl)
        assert m.is_watertight and len(m.split(only_watertight=False)) == 1, f'{stl.name}: not one closed body'
        lo, hi = m.bounds
        size = hi - lo
        px, py = PLATE_POS[key]
        assert size[2] <= 256 and all(abs(c) + s / 2 <= 256 for c, s in zip((px, py), size[:2])), stl.name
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
        insts.append(f'''    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{100 + 20 * k}"/>
    </model_instance>''')
        asm.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tf}" offset="0 0 0" />')
        asm.append(f'   <assemble_item object_id="{oid}" volume_id="0" transform="1 0 0 0 1 0 0 0 1 0 0 0" />')
        cuts.append(f' <object id="{k}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>')
        print(f'  {oname:26s} {size.round(1)} mm, {len(m.faces)} faces, at ({px}, {py}), overrides {overrides}')

    files['3D/3dmodel.model'] = (header + '<resources>\n' + '\n'.join(res) + '\n </resources>\n'
                                 ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
                                 + '\n'.join(items) + '\n </build>\n</model>\n').encode()
    files['3D/_rels/3dmodel.model.rels'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        + '\n'.join(rels) + '\n</Relationships>').encode()
    files['Metadata/model_settings.config'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + '\n'.join(ms_objs)
        + '\n  <plate>' + plate_meta + '\n'.join(insts).lstrip() + '\n  </plate>\n  <assemble>\n'
        + '\n'.join(asm) + '\n  </assemble>\n</config>\n').encode()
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
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
