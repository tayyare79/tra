"""blender -b -t 2 -P blender/heads.py -- /path/to/mpfb2
Only the CC0 head/neck region is exported, in tenths of millimetres.
"""
import bpy, gzip, json, sys
from pathlib import Path
data = Path(sys.argv[-1]) / 'src/mpfb/data'


def human(sex):
    vertices, faces = [], []
    group = None
    for line in (data/'3dobjs/base.obj').read_text().splitlines():
        if line.startswith('v '):
            vertices.append(list(map(float, line.split()[1:])))
        elif line.startswith('g '):
            group = line.split()[1]
        elif line.startswith('f ') and group == 'body':
            faces.append([int(i.split('/')[0])-1 for i in line.split()[1:]])

    blends = [('caucasian', .71), ('african', .16), ('asian', .13), ('universal', 1)]
    for prefix, weight in blends:
        suffix = '-averagemuscle-averageweight' if prefix == 'universal' else ''
        name = f'{prefix}-{sex}-young{suffix}.target.gz'
        with gzip.open(data/'targets/macrodetails'/name, 'rt') as source:
            for line in source:
                index, *delta = line.split()
                for axis, amount in enumerate(delta):
                    vertices[int(index)][axis] += float(amount)*weight
    return vertices, faces


def crop(sex):
    verts, faces = human(sex)
    top = max(verts[i][1] for f in faces for i in f)
    depth = .53 if sex == 'male' else .45
    cut = 2.57 if sex == 'male' else 2.48
    faces = [f for f in faces if all(verts[i][1] >= top-cut for i in f)]
    ids = sorted({i for f in faces for i in f})
    remap = {i:j for j,i in enumerate(ids)}
    points = [(verts[i][0], verts[i][1]-top, verts[i][2]-depth) for i in ids]
    mesh = bpy.data.meshes.new(sex)
    mesh.from_pydata(points, [], [[remap[i] for i in f] for f in faces])
    ob = bpy.data.objects.new(sex,mesh)
    bpy.context.collection.objects.link(ob)
    mod = ob.modifiers.new('LOD','DECIMATE')
    mod.ratio = min(1, 1580/sum(len(f)-2 for f in faces))
    graph = bpy.context.evaluated_depsgraph_get()
    low = ob.evaluated_get(graph).data
    low.calc_loop_triangles()
    return dict(p=[round(x*1000) for v in low.vertices for x in v.co],
                i=[i for t in low.loop_triangles for i in t.vertices])

path = Path(__file__).resolve().parent.parent/'public/assets/heads.json'
path.write_text(json.dumps([crop(s) for s in ('male','female')],separators=(',',':')))
