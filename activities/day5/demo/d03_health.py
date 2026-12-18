# Local health/API contract smoke test; cloud service has no public write endpoint.
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json, os
from urllib.request import urlopen
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/health":
            self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(json.dumps({"status":"ok","revision":os.getenv("REVISION","local"),"mode":"synthetic-health-only"}).encode())
        else:self.send_error(404)
def serve():ThreadingHTTPServer(("0.0.0.0",8000),H).serve_forever()
if __name__=="__main__":
    import sys,threading
    if "--serve" in sys.argv:serve()
    else:
        server=ThreadingHTTPServer(("127.0.0.1",0),H);threading.Thread(target=server.serve_forever,daemon=True).start()
        with urlopen(f"http://127.0.0.1:{server.server_port}/health") as r:assert r.status==200;print(r.read().decode())
        server.shutdown();server.server_close()
