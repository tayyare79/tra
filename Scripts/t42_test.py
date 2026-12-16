"""Compare Kordon sweeps to visible triangles, write auditable CSVs and fail on ghosts."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import subprocess
import tempfile


def read_scene(log):
    rows = defaultdict(list)
    with log.open(errors='replace') as source:
        for line in source:
            if 'T42DATA ' not in line:
                continue
            for row in line.split('T42DATA ', 1)[1].strip().split('|'):
                if row:
                    kind, *fields = row.split(',')
                    rows[kind].append(fields)
    if len(rows['END']) != 1:
        raise ValueError('Missing or duplicate T42 END record')
    lines, steps, hits, boxes = map(int, rows['END'][0])
    if (hits != len(rows['H']) or boxes != len(rows['B']) or
            lines - len(rows['R']) < 100 or len(rows['R']) < 367 or
            hits < 1000 or steps < 380000 or not rows['M']):
        raise ValueError('Incomplete scan')
    return rows


def geometry(rows, directory, web, procedural):
    # Moving people are outside the frozen street test. An unrelated
    # passer-by, sky dome or tuft of grass cannot validate a wall.
    omit = ('Adim', 'Piknik', 'Uzan', 'Bekle', 'Frey', 'Masa0', 'Masa1', 'Masa2', 'Masa3')
    for name, *pose in sorted(rows['M']):
        if name.startswith(omit) or name in ('Ot0', 'Ot1', 'Ot2', 'SM_SkySphere'):
            continue
        prefix = 'Web_' if web and (name.startswith('Blok') or name in ('CumhuriyetAgaci', 'AtliAnit') or (directory / ('Web_' + name + '.bin')).is_file()) else ''
        yield name, directory / (prefix + name + '.bin'), pose
    yield 'Procedural', procedural or directory / 'Procedural.bin', '0 0 0 0 0 0 1 1 1 1'.split()


def distances(rows, args):
    data = [str(len(rows['H']))] + [' '.join(h[4:7]) for h in rows['H']]
    for name, path, pose in geometry(rows, args.meshes, args.web, args.procedural):
        if not path.is_file():
            raise FileNotFoundError(path)
        data.append(' '.join([name, json.dumps(str(path), ensure_ascii=False), *pose]))
    with tempfile.TemporaryDirectory() as tmp:
        program = Path(tmp) / 'distance'
        subprocess.run(['c++', '-std=c++17', '-O3', Path(__file__).with_name('t42_distance.cpp'), '-o', program], check=True)
        result = subprocess.check_output([program], input='\n'.join(data)+'\n', text=True)
    return result.splitlines()


def road_contacts(folder):
    # Match Kesit, KesitV6 and the zero-height strip in Zemin. Use the
    # bike centre, not its front contact, when locating the rider.
    src = Path(__file__).resolve().parents[1] / 'Source/Kordon/Private'
    north = (src/'Kiyi.inl').read_text().split('Road[] = {', 1)[1].split('}', 1)[0]
    north = [float(x) for x in north.split(',')]
    south = (src/'Uzanti.inl').read_text().split('};', 1)[0]
    south = [float(x) for x in re.findall(r'\{(-?[0-9.]+),', south)]
    if len(north) != 151 or len(south) != 446:
        raise ValueError('Review Kordon road samples')
    count = 0
    with (folder/'temas.csv').open() as f, (folder/'yol.csv').open('w') as g:
        rows = csv.DictReader(f)
        output = csv.DictWriter(g, fieldnames=rows.fieldnames)
        output.writeheader()
        for r in rows:
            if r['hayalet'] != '1':
                continue
            x, y = float(r['motor_x']), float(r['motor_y'])
            if y < -23500:
                curve, t, left, right = south, -y/100-235, -261, 535
            else:
                curve, t, left, right = north, (6500-y)/200, -258, 782
            i = max(0, min(len(curve)-2, int(t)))
            axis = curve[i] + (curve[i+1]-curve[i])*(t-i)
            if left <= x-axis < right:
                output.writerow(r)
                count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--meshes', type=Path, default=Path('Saved/T42'))
    parser.add_argument('--procedural', type=Path)
    parser.add_argument('--web', action='store_true')
    parser.add_argument('--baseline', action='store_true')
    args = parser.parse_args()
    rows = read_scene(args.log)
    boxes = {b[0]: b for b in rows['B']}
    args.output.mkdir(parents=True, exist_ok=True)
    ghosts = Counter()
    stalls = set()
    checked = Counter()
    quay_lines, south_lines = set(), set()
    fields = 'kutu etiket cx cy cz rx ry rz aci'.split()
    with (args.output/'kutular.csv').open('w') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(boxes.values())
    with (args.output/'temas.csv').open('w') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields + 'hat adim gecis x y z motor_x motor_y once_cm_s sonra_cm_s ic_ice cim kayip_yuzde mesh60 mesafe_cm hayalet takilma'.split())
        for h, result in zip(rows['H'], distances(rows, args), strict=True):
            box = boxes[h[3]]
            dist, name = result.split()
            ghost = float(dist) > 60
            loss = 100 * (1 - abs(float(h[10])) / max(abs(float(h[9])), .001))
            stall = ghost and h[12] == '1' and loss > 30
            if stall:
                stalls.add(h[1])
            if ghost:
                ghosts[box[1]] += 1
            checked[box[1]] += 1
            if box[1] == 'Rihtim' and int(h[0]) > 100:
                quay_lines.add(int(h[0]))
            if box[1] == 'Set' and float(box[3]) == -67100 and int(h[0]) <= 100:
                south_lines.add(int(h[0]))
            writer.writerow(box + h[:3] + h[4:] + [round(loss, 3), '' if ghost else name,
                                                 '' if ghost else dist, int(ghost), int(stall)])
    lines, steps, hits, count = map(int, rows['END'][0])
    summary = dict(boyuna=lines-len(rows['R']), enine=len(rows['R']), adim=steps, temas=hits,
                   kutu=count, hayalet=sum(ghosts.values()), takilma=len(stalls),
                   sinir_asimi=len(rows['OUT']), rihtim_hatti=len(quay_lines),
                   guney_hatti=len(south_lines), yolda_hayalet=road_contacts(args.output),
                   hayalet_etiket=ghosts, temas_etiket=checked)
    report = json.dumps(summary, ensure_ascii=False, indent=2)
    print(report)
    (args.output/'ozet.json').write_text(report+'\n')
    # The longitudinal sweeps start 125 cm south of Y=6500 and move
    # away from that boundary. Check the actual two rails on the north
    # side, keeping the road opening clear, in addition to the swept ends.
    north = [(float(b[2]), float(b[5])) for b in boxes.values()
             if b[1] == 'Sinir' and float(b[3]) == 6500 and float(b[7]) >= 40]
    if not {(2830.5, 2310.5), (-961., 437.)}.issubset(north):
        raise SystemExit('North boundary missing')
    if not all(checked[tag] for tag in ('Rihtim','Set','Kafe','Baba','Park','Iskele')):
        raise SystemExit('Missing coverage')
    if not args.baseline and (quay_lines != set(range(101, 468)) or south_lines != set(range(1, 101))):
        raise SystemExit('A line missed the quay or southern barrier')
    if rows['OUT'] or ((ghosts or stalls) and not args.baseline):
        raise SystemExit('Kordon regression')


if __name__ == '__main__':
    main()
