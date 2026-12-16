"""Build Bambu Studio project files for Eric's X2D from the freshly built STLs.

Keeps the printer / filament / process settings of a Studio-saved X2D project (the template),
switches the process to "0.12mm High Quality @BBL X2D", and writes new objects:

  food_processor_x2d.3mf                 every part: base (+ gray logo), blade, bowl, lids 1-3
  food_processor_x2d_reprint_base_lid.3mf  base (+ gray logo) and lids 1-3 only

Filament slots (as Studio mapped them on the X2D): 1 = translucent gray PETG (AMS, main nozzle),
2 = black matte PETG (external spool, aux nozzle). The logo is a second part inside the base
object with its own filament, the same thing Studio's own text tool makes.

Run after build_food_processor.py:
    python food_processor/x2d_project.py [TEMPLATE.3mf]
The default template is food_processor_x2d.3mf itself (read fully before it is overwritten).
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
GRAY, BLACK = 1, 2

# "0.12mm High Quality @BBL X2D" = "0.20mm Standard @BBL X2D" + these keys (flattened from
# bambulab/BambuStudio resources/profiles/BBL/process/*.json). A prime tower (needed for the two
# nozzles) requires one layer height for every object on the plate, so the whole plate goes 0.12.
PROCESS_012 = {
    'print_settings_id': '0.12mm High Quality @BBL X2D',
    'bottom_color_penetration_layers': '5',
    'bottom_shell_layers': '5',
    'bridge_flow': '1.5',
    'bridge_speed': ['25', '25', '25', '25', '25', '25'],
    'default_acceleration': ['4000', '4000', '4000', '1000', '1000', '1000'],
    'initial_layer_speed': ['50', '40', '40', '50', '50', '50'],
    'inner_wall_speed': ['150', '120', '120', '100', '100', '100'],
    'internal_solid_infill_speed': ['180', '150', '150', '100', '100', '100'],
    'layer_height': '0.12',
    'outer_wall_speed': ['60', '60', '60', '50', '50', '50'],
    'prime_tower_width': '60',
    'sparse_infill_pattern': 'gyroid',
    'sparse_infill_speed': ['150', '100', '100', '100', '100', '100'],
    'support_bottom_z_distance': '0.12',
    'support_threshold_angle': '20',
    'support_top_z_distance': '0.12',
    'top_shell_thickness': '0.6',
    'top_surface_speed': ['150', '150', '150', '100', '100', '100'],
    'enable_overhang_speed': ['1', '1', '1', '1', '1', '1'],
    'initial_layer_infill_speed': ['105', '70', '70', '100', '100', '100'],
    'outer_wall_acceleration': ['2000', '2000', '2000', '1000', '1000', '1000'],
    'overhang_2_4_speed': ['40', '40', '40', '40', '40', '40'],
    'overhang_3_4_speed': ['30', '30', '30', '30', '30', '30'],
    'overhang_4_4_speed': ['20', '20', '20', '20', '20', '20'],
    'top_surface_acceleration': ['2000', '2000', '2000', '2000', '2000', '2000'],
}

# v5 print: every part stayed down but the prime tower came loose and fell over (spaghetti).
# v6: hotter textured-PEI bed for both PETGs and a real brim on the prime tower.
FILAMENT_BED = {'textured_plate_temp': ['80', '80'], 'textured_plate_temp_initial_layer': ['80', '80']}
PROCESS_EXTRA = {'prime_tower_brim_width': '5'}
DIFF_TO_SYSTEM = ['enable_arc_fitting;prime_tower_brim_width',
                  'textured_plate_temp;textured_plate_temp_initial_layer',
                  'textured_plate_temp;textured_plate_temp_initial_layer', '']

LIDS = [("lid_1", "lid 1 (loosest)"), ("lid_2", "lid 2 (middle)"), ("lid_3", "lid 3 (tightest)")]
FULL = [  # (object name, [(part stl, part name, filament)], plate x, plate y) on the 256 mm bed
    ("base", [("base", "base", BLACK), ("logo", "logo", GRAY)], 80, 150),
    ("bowl", [("bowl", "bowl", GRAY)], 115, 150),
    ("blade", [("blade", "blade", BLACK)], 150, 150),
] + [(label, [(stl, stl, GRAY)], x, 110) for (stl, label), x in zip(LIDS, (80, 110, 140))]
REPRINT = [
    ("base", [("base", "base", BLACK), ("logo", "logo", GRAY)], 109, 148),
] + [(label, [(stl, stl, GRAY)], x, 110) for (stl, label), x in zip(LIDS, (80, 109, 138))]

NS = ('<model unit="millimeter" xml:lang="en-US" '
      'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">')
REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"


def mesh_xml(m: trimesh.Trimesh) -> str:
    v = '\n'.join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x, y, z in m.vertices)
    t = '\n'.join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in m.faces)
    return f'   <mesh>\n    <vertices>\n{v}\n    </vertices>\n    <triangles>\n{t}\n    </triangles>\n   </mesh>'


def build(template: dict[str, bytes], objects, out: Path, stl_dir: Path = HERE):
    files = dict(template)
    for k in [k for k in files if k.startswith('3D/Objects/')] + ['Metadata/plate_1.json']:
        files.pop(k, None)

    top_tpl = files['3D/3dmodel.model'].decode()
    header = top_tpl[:top_tpl.index('<resources>')]
    header = re.sub(r'(<metadata name="DesignerUserId">)[^<]*', r'\1', header)  # no account id
    ms_tpl = files['Metadata/model_settings.config'].decode()
    plate_meta = re.search(r'<plate>(.*?)<model_instance>', ms_tpl, re.S).group(1)

    res, items, rels, ms_objs, insts, asm, cuts = [], [], [], [], [], [], []
    nid = 0
    for k, (oname, parts, px, py) in enumerate(objects, start=1):
        meshes = [(trimesh.load(stl_dir / f'{stl}.stl'), pname, fil) for stl, pname, fil in parts]
        allv = np.vstack([m.vertices for m, _, _ in meshes])
        lo, hi = allv.min(0), allv.max(0)
        c = (lo + hi) / 2
        sub, comps, ms_parts, vol_asm = [], [], [], []
        for j, (m, pname, fil) in enumerate(meshes):
            nid += 1
            m = trimesh.Trimesh(m.vertices - c, m.faces, process=False)
            sub.append(f'  <object id="{nid}" p:UUID="{k:04x}{j:04x}-81cb-4c03-9d28-80fed5dfa1dc" '
                       f'type="model">\n{mesh_xml(m)}\n  </object>')
            comps.append(f'    <component p:path="/3D/Objects/object_{k}.model" objectid="{nid}" '
                         f'p:UUID="{k:04x}{j:04x}-b206-40ff-9872-83e8017abed1" '
                         f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            ms_parts.append(f'''    <part id="{nid}" subtype="normal_part">
      <metadata key="name" value="{pname}"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="source_file" value="{pname}.stl"/>
      <metadata key="source_object_id" value="0"/>
      <metadata key="source_volume_id" value="0"/>
      <metadata key="source_offset_x" value="0"/>
      <metadata key="source_offset_y" value="0"/>
      <metadata key="source_offset_z" value="0"/>
      <metadata key="extruder" value="{fil}"/>
      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>''')
            vol_asm.append(j)
        nid += 1
        oid = nid
        files[f'3D/Objects/object_{k}.model'] = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n{NS}\n'
            f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            + '\n'.join(sub) + '\n </resources>\n <build/>\n</model>\n').encode()
        res.append(f'  <object id="{oid}" p:UUID="{k:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
                   f'   <components>\n' + '\n'.join(comps) + '\n   </components>\n  </object>')
        tz = (hi[2] - lo[2]) / 2
        tf = f'1 0 0 0 1 0 0 0 1 {px} {py} {tz:.6f}'
        items.append(f'  <item objectid="{oid}" p:UUID="{oid:08x}-b1ec-4553-aec9-835e5b724bb4" '
                     f'transform="{tf}" printable="1"/>')
        rels.append(f' <Relationship Target="/3D/Objects/object_{k}.model" Id="rel-{k}" Type="{REL}"/>')
        faces = sum(len(m.faces) for m, _, _ in meshes)
        ms_objs.append(f'''  <object id="{oid}">
    <metadata key="name" value="{oname}"/>
    <metadata key="extruder" value="{parts[0][2]}"/>
    <metadata face_count="{faces}"/>
''' + '\n'.join(ms_parts) + '\n  </object>')
        insts.append(f'''    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{100 + 20 * k}"/>
    </model_instance>''')
        asm.append(f'   <assemble_item object_id="{oid}" instance_id="0" transform="{tf}" offset="0 0 0" />')
        asm += [f'   <assemble_item object_id="{oid}" volume_id="{j}" transform="1 0 0 0 1 0 0 0 1 0 0 0" />'
                for j in vol_asm]
        cuts.append(f' <object id="{k}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>')
        print(f'  {oname:16s} parts {[p[1] for p in parts]} faces {faces} at ({px}, {py})')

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
    for key, val in {**PROCESS_012, **PROCESS_EXTRA, **FILAMENT_BED}.items():
        assert key in cfg, key
        cfg[key] = val
    cfg['different_settings_to_system'] = DIFF_TO_SYSTEM
    files['Metadata/project_settings.config'] = json.dumps(cfg, indent=4).encode()

    out.unlink(missing_ok=True)
    order = ['[Content_Types].xml', '_rels/.rels'] + [n for n in files if n not in
                                                      ('[Content_Types].xml', '_rels/.rels')]
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in order:
            z.writestr(n, files[n])
    print('wrote', out.name)


def main():
    tpl_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'food_processor_x2d.3mf'
    with zipfile.ZipFile(tpl_path) as z:
        template = {i.filename: z.read(i.filename) for i in z.infolist()}
    build(template, FULL, HERE / 'food_processor_x2d.3mf')
    build(template, REPRINT, HERE / 'food_processor_x2d_reprint_base_lid.3mf')


if __name__ == '__main__':
    main()
