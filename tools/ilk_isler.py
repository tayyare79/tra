"""Sadece yerel Markdown listelerini oku. Ağ çağrısı yok."""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def rows(name):
    lines = (DOCS / name).read_text(encoding='utf-8').splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith('|'))
    table = lines[start:]
    if len(table) < 3 or not table[1].startswith('|---'):
        raise ValueError(name)
    for line in table[2:]:
        if not line.startswith('| '):
            break
        yield [c.strip() for c in line.strip('|').split('|')]


def plan():
    labels = {}
    for (names, _), color in zip(rows('GITHUB.md'),
                                 ['754AC6','16824A','106FA1','2354AB','A34712','536375'], strict=True):
        for name in names.split(', '):
            if name in labels or not 0 < len(name) <= 50:
                raise ValueError(name)
            labels[name] = color
    issues = {}
    for title, detail, level, tags in rows('ILK_ISLER.md'):
        difficulty = {'Kolay': ['kolay', 'good first issue'], 'Orta': ['orta']}[level]
        chosen = tags.split(', ') + difficulty
        if not detail or not title or title in issues or not set(chosen) <= labels.keys():
            raise ValueError(title)
        scope = 'Hafif oyun (lite/)' if 'web' in chosen else 'Ana oyun ve topluluk'
        body = f'{scope} · {level}\n\n{detail}\n\nBaşlamadan önce kapsamı burada belirt. PR içinde test sonucunu paylaş. Kişisel bilgi ekleme.\n\nGörev listesi docs/ILK_ISLER.md içinde.'
        issues[title] = (body, chosen)
    if not issues or 'katılım' not in labels:
        raise ValueError('Boş görev listesi veya başvuru etiketi eksik')
    return labels, issues
