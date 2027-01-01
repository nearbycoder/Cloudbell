"""Run the bundled browser player locally using Python 3.8+."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


class GameFiles(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".js": "text/javascript",
    }


if __name__ == "__main__":
    path = Path(__file__).resolve().parent / "docs" / "play"
    if not (path / "index.html").exists():
        raise SystemExit("Build the browser player first. See README.md.")
    handler = partial(GameFiles, directory=str(path))
    with ThreadingHTTPServer(("127.0.0.1", 8167), handler) as server:
        url = "http://127.0.0.1:8167/"
        print("Open", url, "and keep this window open. Press Ctrl+C to exit.")
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
