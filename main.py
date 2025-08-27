import socket
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import os

HOST = '0.0.0.0'
PORT = 3001
SOCKET_HOST = '127.0.0.1'  # якщо Docker: "socket_server" або "webapp"
SOCKET_PORT = 5001

TEMPLATES_DIR = "templates"
STATIC_DIR = "static"

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path in ['/', '/index.html']:
            self.send_html('index.html')
        elif self.path == '/message.html':
            self.send_html('message.html')
        elif self.path.startswith('/static/'):
            self.send_static(self.path)
        else:
            self.send_html('error.html', code=404)

    def do_POST(self):
        if self.path == '/send_message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = parse_qs(post_data.decode('utf-8'))

            username = data.get('username', [''])[0].strip()
            message = data.get('message', [''])[0].strip()

            # Відправка на Socket-сервер
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.connect((SOCKET_HOST, SOCKET_PORT))
                    payload = f"{username}|{message}"
                    s.sendall(payload.encode('utf-8'))
            except Exception as e:
                print("Error sending to socket server:", e)

            self.send_html('message.html')
        else:
            self.send_html('error.html', code=404)

    def send_html(self, filename, code=200):
        try:
            with open(os.path.join(TEMPLATES_DIR, filename), 'rb') as f:
                content = f.read()
            self.send_response(code)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(content)
        except:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

    def send_static(self, path):
        # Перетворюємо '/static/style.css' -> 'static/style.css'
        filepath = path.lstrip('/')
        if os.path.exists(filepath):
            self.send_response(200)
            if filepath.endswith('.css'):
                self.send_header('Content-Type', 'text/css')
            elif filepath.endswith('.png'):
                self.send_header('Content-Type', 'image/png')
            else:
                self.send_header('Content-Type', 'application/octet-stream')
            self.end_headers()
            with open(filepath, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.send_html('error.html', code=404)

if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), SimpleHTTPRequestHandler)
    print(f"HTTP server running on http://{HOST}:{PORT}")
    server.serve_forever()
