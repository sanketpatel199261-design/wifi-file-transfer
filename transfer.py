import os
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler
import cgi

# जिस फोल्डर में फाइलें सेव होंगी (उसी फोल्डर में 'Received_Files' नाम से फोल्डर बन जाएगा)
UPLOAD_DIR = os.path.join(os.getcwd(), "Received_Files")
os.makedirs(UPLOAD_DIR, exist_ok=True)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Wi-Fi File Transfer</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center; padding: 30px; background: #f4f4f9; }
        .box { background: white; padding: 25px; border-radius: 12px; max-width: 400px; margin: auto; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
        input[type="file"] { margin: 20px 0; width: 100%; }
        button { background: #28a745; color: white; border: none; padding: 12px 25px; font-size: 16px; border-radius: 6px; cursor: pointer; width: 100%; }
        button:hover { background: #218838; }
    </style>
</head>
<body>
    <div class="box">
        <h2>PC में फाइल भेजें</h2>
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="files" multiple required><br>
            <button type="submit">Upload to Windows 7</button>
        </form>
    </div>
</body>
</html>
"""

class FileTransferHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        form = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={'REQUEST_METHOD': 'POST', 'CONTENT_TYPE': self.headers['Content-Type']}
        )
        files = form['files']
        if not isinstance(files, list):
            files = [files]
            
        count = 0
        for file_item in files:
            if file_item.filename:
                filepath = os.path.join(UPLOAD_DIR, os.path.basename(file_item.filename))
                with open(filepath, 'wb') as f:
                    f.write(file_item.file.read())
                count += 1
                
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        msg = f"<h2 style='text-align:center; font-family:Arial; margin-top:50px;'>✅ {count} फाइल(ें) PC में सेव हो गई हैं!</h2><p style='text-align:center;'><a href='/'>और फाइलें भेजें</a></p>"
        self.wfile.write(msg.encode("utf-8"))

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

if __name__ == "__main__":
    PORT = 8000
    ip = get_local_ip()
    print("=========================================")
    print(f"फाइलें यहाँ सेव होंगी: {UPLOAD_DIR}")
    print(f"फोन के ब्राउज़र में यह लिंक खोलें: http://{ip}:{PORT}")
    print("=========================================")
    server = HTTPServer(("0.0.0.0", PORT), FileTransferHandler)
    server.serve_forever()
  
