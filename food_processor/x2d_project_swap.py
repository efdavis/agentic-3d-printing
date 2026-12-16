"""Swap freshly built STLs into a Bambu Studio project Eric saved (keeps his X2D printer, PETG
filament and process settings). Optional 4th/5th args write a subset plate, e.g. a reprint:

    python food_processor/x2d_project_swap.py SAVED.3mf food_processor OUT.3mf REPRINT.3mf base,lid
"""
import re, sys, shutil, zipfile, numpy as np, trimesh
from pathlib import Path
def main(src, stl_dir, out):
    src, stl_dir, out = Path(src), Path(stl_dir), Path(out)
    work = Path('/tmp/fp/x2d/work'); shutil.rmtree(work, ignore_errors=True)
    with zipfile.ZipFile(src) as z: z.extractall(work)
    names = {1: 'base', 2: 'blade', 3: 'bowl', 4: 'lid'}
    top = (work/'3D/3dmodel.model').read_text()
    ms = (work/'Metadata/model_settings.config').read_text()
    outer_id = {1: '2', 2: '4', 3: '6', 4: '8'}
    for i, n in names.items():
        m = trimesh.load(stl_dir/f'{n}.stl')
        lo, hi = m.bounds; c = (lo + hi) / 2
        v = m.vertices - c
        f = m.faces
        p = work/f'3D/Objects/object_{i}.model'
        s = p.read_text()
        a = s.index('<mesh>'); b = s.index('</mesh>') + len('</mesh>')
        vx = '\n'.join(f'     <vertex x="{x:.6f}" y="{y:.6f}" z="{z:.6f}"/>' for x, y, z in v)
        tx = '\n'.join(f'     <triangle v1="{p0}" v2="{p1}" v3="{p2}"/>' for p0, p1, p2 in f)
        s = s[:a] + f'<mesh>\n    <vertices>\n{vx}\n    </vertices>\n    <triangles>\n{tx}\n    </triangles>\n   </mesh>' + s[b:]
        p.write_text(s)
        # keep x/y placement, put the part on the bed (z = half height)
        pat = re.compile(rf'(<item objectid="{outer_id[i]}"[^>]*transform="1 0 0 0 1 0 0 0 1 )([-\d.]+) ([-\d.]+) ([-\d.]+)(")')
        top, k = pat.subn(lambda mm: f'{mm.group(1)}{mm.group(2)} {mm.group(3)} {(hi[2]-lo[2])/2:.6f}{mm.group(5)}', top)
        assert k == 1, n
        # face counts in model_settings for this object
        blk = re.compile(rf'(<object id="{outer_id[i]}">.*?</object>)', re.S)
        def fix(mm):
            t = re.sub(r'face_count="\d+"', f'face_count="{len(f)}"', mm.group(1))
            return t
        ms, k = blk.subn(fix, ms); assert k == 1, n
        print(n, len(v), 'verts', len(f), 'faces', 'h', round(hi[2]-lo[2], 2))
    (work/'3D/3dmodel.model').write_text(top)
    (work/'Metadata/model_settings.config').write_text(ms)
    # drop stale slice result metadata so Studio re-slices cleanly
    for stale in ['Metadata/plate_1.json']:
        (work/stale).unlink(missing_ok=True)
    out.unlink(missing_ok=True)
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            fp = work/info.filename
            if fp.exists():
                zout.write(fp, info.filename)
    print('wrote', out)


def subset(full_3mf, keep, out):
    """Copy of a swapped project with only the named parts (e.g. a reprint plate)."""
    names = {1: 'base', 2: 'blade', 3: 'bowl', 4: 'lid'}
    outer = {1: '2', 2: '4', 3: '6', 4: '8'}
    drop = [i for i, n in names.items() if n not in keep]
    with zipfile.ZipFile(full_3mf) as z:
        files = {i.filename: z.read(i.filename) for i in z.infolist()}
    top = files['3D/3dmodel.model'].decode()
    ms = files['Metadata/model_settings.config'].decode()
    rels = files['3D/_rels/3dmodel.model.rels'].decode()
    cut = files.get('Metadata/cut_information.xml', b'').decode()
    for i in drop:
        o = outer[i]
        top, k1 = re.subn(rf'\s*<object id="{o}" [^>]*>.*?</object>', '', top, flags=re.S)
        top, k2 = re.subn(rf'\s*<item objectid="{o}"[^>]*/>', '', top)
        ms, k3 = re.subn(rf'\s*<object id="{o}">.*?</object>', '', ms, flags=re.S)
        ms, k4 = re.subn(rf'\s*<model_instance>\s*<metadata key="object_id" value="{o}"/>.*?</model_instance>', '', ms, flags=re.S)
        rels, k5 = re.subn(rf'\s*<Relationship Target="/3D/Objects/object_{i}.model"[^>]*/>', '', rels)
        cut = re.sub(rf'\s*<object id="{i}">.*?</object>', '', cut, flags=re.S)
        assert (k1, k2, k3, k4, k5) == (1, 1, 1, 1, 1), (names[i], k1, k2, k3, k4, k5)
        files.pop(f'3D/Objects/object_{i}.model')
    files['3D/3dmodel.model'] = top.encode(); files['Metadata/model_settings.config'] = ms.encode()
    files['3D/_rels/3dmodel.model.rels'] = rels.encode()
    if cut: files['Metadata/cut_information.xml'] = cut.encode()
    Path(out).unlink(missing_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)
    print('wrote', out, 'with', keep)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
    if len(sys.argv) > 5:
        subset(sys.argv[3], sys.argv[5].split(','), sys.argv[4])
