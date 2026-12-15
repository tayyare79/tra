"""Yerelde yalnız public/ dizinini sunar. Pages için --index-only yeterli."""
import argparse
import gzip
import io
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import partial

PUBLIC = Path(__file__).resolve().parents[1] / 'public'


def index_models():
    folder = PUBLIC / 'assets' / 'simgeler'
    files = [name for name in ['anit.glb'] if (folder / name).is_file()]
    index = folder / 'optional.json'
    content = json.dumps(files) + '\n'
    if not index.exists() or index.read_text() != content:
        index.write_text(content)


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.mjs': 'text/javascript'}

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.is_dir() and self.path.split('?')[0].endswith('/'):
            path /= 'index.html'
        if (self.server.compress and 'gzip' in self.headers.get('Accept-Encoding', '')
                and path.suffix in {'.js', '.mjs', '.css', '.html', '.json', '.hdr', '.glb'}
                and path.is_file()):
            raw = path.read_bytes()
            body = gzip.compress(raw, 6)
            if len(body) < len(raw):
                self.send_response(200)
                self.send_header('Content-Type', self.guess_type(str(path)))
                self.send_header('Content-Encoding', 'gzip')
                self.send_header('Vary', 'Accept-Encoding')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                return io.BytesIO(body)
        return super().send_head()


class Server(ThreadingHTTPServer):
    request_queue_size = 100


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--index-only', action='store_true')
    parser.add_argument('--port', type=int, default=8764)
    parser.add_argument('--gzip', action='store_true')
    args = parser.parse_args()
    index_models()
    if not args.index_only:
        with Server(('127.0.0.1', args.port), partial(Handler, directory=str(PUBLIC))) as server:
            server.compress = args.gzip
            print(f'http://127.0.0.1:{args.port}/', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
