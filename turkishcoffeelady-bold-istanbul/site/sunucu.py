# Yerel önizleme sunucusu: Windows'ta .js dosyalarının doğru türde gönderilmesini garanti eder.
import http.server, mimetypes, os, socketserver, webbrowser
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for ext, t in {".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json",
               ".webp": "image/webp", ".svg": "image/svg+xml", ".mp4": "video/mp4", ".hdr": "application/octet-stream",
               ".ttf": "font/ttf", ".html": "text/html"}.items():
    mimetypes.add_type(t, ext)
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript",
                      ".css": "text/css", ".webp": "image/webp", ".mp4": "video/mp4", ".json": "application/json"}
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
PORT = 8000
socketserver.ThreadingTCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), H) as s:
    print(f"Site acik: http://localhost:{PORT}  (kapatmak icin bu pencereyi kapatin)")
    webbrowser.open(f"http://localhost:{PORT}/")
    s.serve_forever()
