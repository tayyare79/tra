"""Çalışma ağacındaki Git adaylarını veya ilk commit'in tam içeriğini denetle."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
from ilk_isler import plan

ROOT = Path(__file__).resolve().parents[1]
MIB = 1024**2
ALLOWED = {'.py','.js','.mjs','.cjs','.html','.css','.md','.txt','.ini','.cs','.cpp',
           '.h','.inl','.uproject','.yml','.json','.sh','.jpg','.webp','.png','.glb',
           '.fbx','.hdr','.umap'}
CHECKS = {
    'yerel yol': rb'(?i)/(?:users|home|volumes)/[a-z0-9._-]+/|[a-z]:\\users\\|/(?:private/)?var/folders/',
    'anahtar': rb'(?i)(?:api[_-]?key|securitytoken|access[_-]?token|client_secret|password|private_key|auth_token|secret_key)["\x27\s]*[:=][\s"\x27]*[a-z0-9_+/.=-]{6,}|-----BEGIN (?:[A-Z0-9]+ )?PRIVATE KEY-----|Bearer [a-z0-9._-]{16,}',
    'kimlik': rb'gh[opusr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{20,}|\bAKIA[A-Z0-9]{16}\b|AIza[A-Za-z0-9_-]{35}|xox[baprs]-[A-Za-z0-9-]{10,}',
    'e-posta': rb'(?i)[\w+.-]@[a-z0-9][a-z0-9.-]{0,120}\.[a-z]{2,20}\b',
    'telefon': rb'(?<![0-9])(?:\+90|0090|0)[ ()-]*[2345]\d\d[ )-]*\d{3}[- ]?\d\d[- ]?\d\d(?!\d)|\+\d{1,3} \(\d{3}\) \d{3}[- ]\d{4}',
}


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


# Uzantısı genel listede olmayan ama bilerek depoda tutulan dosyalar.
EXPLICIT_ALLOWED = {'Browser/cloudflare/schema.sql', 'Browser/cloudflare/wrangler.example.jsonc'}


def check(path, data):
    p = Path(path)
    if (p.suffix not in ALLOWED and path not in EXPLICIT_ALLOWED and
        p.name not in {'.editorconfig','.gitignore','LICENSE','three-LICENSE','_headers'}):
        raise ValueError('Beklenmeyen dosya ' + path)
    if (len(data) > 25*MIB or data.startswith(b'version https://git-lfs') or
        re.search(r'(?i)(^|/)(fab|metahuman|megascans|citysample[^/]*|kaynak|work|yayin|referans|\.env[^/]*)/', path) or
        re.search(r'(?i)(anit|kabartma|suvari|horse|cumhuriyetagaci|_front|r_sag|r_sol)\.(glb|fbx|umap|jpg|webp|png)',path)):
        raise ValueError('Dağıtım dışı ' + path)
    if p.parts[0] == 'Content' and not re.fullmatch(r'Content/Maps/(KordonWeb|Blok(Bulvar|Konak|Gundogdu|Cumhuriyet))\.umap',path):
        raise ValueError(path)
    if p.suffix == '.fbx' and not path.startswith(('Source/V2/','Source/V6/','Source/V9/','Source/Models/','Source/Sokak/')):
        raise ValueError(path)
    if p.suffix in {'.json','.uproject'}:
        json.loads(data)
    if p.suffix == '.md':
        for target in re.findall(r'\]\(([^)]*)\)', data.decode()):
            if target.startswith(('http:','https:','#','<https:')):
                continue
            dest = (ROOT/p.parent/target.split('#')[0]).resolve()
            if not dest.is_relative_to(ROOT) or not dest.exists():
                raise ValueError(f'{path} bağlantısı eksik {target}')
    if p.name == 'rapier.mjs':
        data = re.sub(rb'[A-Za-z0-9+/]{80000,}={0,2}',lambda m: base64.b64decode(m[0]),data)
    # FBX ve haritalarda ASCII ile UTF-16 içindeki okunur dizileri de incele.
    if p.suffix in {'.fbx','.umap','.glb','.jpg','.png','.webp'}:
        data = b'\n'.join(re.findall(rb'[\x20-\x7e]{8,}',data.replace(b'\0',b'')))
    for name, pattern in CHECKS.items():
        # Radiance piksellerini telefon numarası olarak yorumlama.
        target = data.split(b'\n\n',1)[0] if p.suffix == '.hdr' and name == 'telefon' else data
        if re.search(pattern, target):
            raise ValueError(f'{path} içinde olası {name}')


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--head',action='store_true')
    opt = args.parse_args()
    raw = git('ls-tree','-r','--name-only','-z','HEAD') if opt.head else git('ls-files','--cached','--others','--exclude-standard','-z')
    files = sorted(set(raw.decode().split('\0'))-{''})
    if opt.head and any(row.startswith((b'120',b'160')) for row in git('ls-tree','-r','HEAD').splitlines()):
        raise ValueError('Bağlantı veya alt depo')
    digests = {}
    sizes = {}
    for path in files:
        p = ROOT/path
        if not p.is_file() or p.is_symlink() or p.resolve() != p or p.stat().st_size > 25*MIB:
            raise ValueError(path)
        data = git('show','HEAD:'+path) if opt.head else p.read_bytes()
        check(path,data)
        sizes[path] = len(data)
        digests[path] = hashlib.sha256(data).hexdigest()
    if sum(sizes.values()) > 250*MIB:
        raise ValueError('Toplam boyut bütçesi')
    labels, issues = plan()
    largest = max(sizes,key=sizes.get)
    print(len(files),'dosya,',sum(sizes.values()),'bayt, en büyük',largest,sizes[largest])
    print(len(labels),'etiket,',len(issues),'görev')
    print(hashlib.sha256(json.dumps(digests,sort_keys=True).encode()).hexdigest())


if __name__ == '__main__':
    main()
