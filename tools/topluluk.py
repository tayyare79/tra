"""Yalnız ilk kurulum. Onaysız veya argümansız çağrı ağ erişimi yapmaz."""
import json
import os
import subprocess
import sys
from ilk_isler import plan

REPO = 'traturkiye/tra'


def gh(*args):
    return subprocess.check_output(['gh', *args], text=True).strip()


def main():
    labels, issues = plan()
    print(f'{len(labels)} etiket, {len(issues)} ilk iş, Discussions')
    if len(sys.argv) == 1:
        return
    if len(sys.argv) != 2 or os.environ.get('TRA_ONAY') != sys.argv[1]:
        sys.exit('Aşama onayı gerekli')
    stage = sys.argv[1]
    if stage not in ('etiket', 'isler', 'discussions') or os.environ.get('GH_HOST') != 'github.com':
        sys.exit('Beklenmeyen hedef')
    repo = json.loads(gh('api', 'repos/'+REPO))
    if repo['full_name'] != REPO or repo['private'] or str(repo['id']) != os.environ.get('TRA_REPO_ID'):
        sys.exit('Depo kimliği uyuşmuyor')
    if stage == 'etiket':
        existing = {s.casefold() for s in gh('label', 'list', '-R', REPO, '--limit', '1000',
                                            '--json', 'name', '--jq', '.[].name').splitlines()}
        for label, color in labels.items():
            if label.casefold() not in existing:
                gh('label', 'create', label, '--color', color, '-R', REPO)
    elif stage == 'isler':
        existing = set(gh('issue', 'list', '-R', REPO, '--limit', '1000', '--state', 'all',
                          '--json', 'title', '--jq', '.[].title').splitlines())
        for title, (body, tags) in issues.items():
            if title not in existing:
                print(gh('issue', 'create', '-R', REPO, '--title', title,
                         '--body', body, '--label', ','.join(tags)))
    else:
        query = """mutation($id: ID!) {
          updateRepository(input:{repositoryId:$id,hasDiscussionsEnabled:true}) {
            repository { hasDiscussionsEnabled }
          }
        }"""
        gh('api', 'graphql', '-f', 'query='+query, '-f', 'id='+repo['node_id'])
        query = """query($id: ID!) { node(id:$id) { ... on Repository {
          hasDiscussionsEnabled discussionCategories(first:25){nodes{name}}
        } } }"""
        data = json.loads(gh('api','graphql','-f','query='+query,'-f','id='+repo['node_id']))['data']['node']
        names = {c['name'] for c in data['discussionCategories']['nodes']}
        print('Kategoriler', sorted(names))
        missing = {'Announcements', 'General', 'Ideas', 'Q&A'} - names
        if not data['hasDiscussionsEnabled'] or missing:
            sys.exit('Kategori ekranını kontrol et ' + ', '.join(sorted(missing)))


if __name__ == '__main__':
    main()
