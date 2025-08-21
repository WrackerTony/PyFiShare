#!/usr/bin/env python3

import http.server
import socketserver
import socket
import os
import ssl
import json
import string
import random
import urllib.parse
import html
import platform
from functools import partial
from pathlib import Path

# Constants
SECRET_KEY = input("Enter the secret key: ")

DEFAULT_PORT = 8443  # Changed to 8443 for HTTPS
SSL_CERT_FILE = "server.cert"
SSL_KEY_FILE = "server.key"

# HTML Templates
HTML_HEADER = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Secure File Server</title>
    <style>
        :root {
            --primary-color: #3498db;
            --secondary-color: #2980b9;
            --background-color: #f5f5f5;
            --card-color: #ffffff;
            --text-color: #333333;
            --border-color: #dddddd;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: var(--background-color);
            color: var(--text-color);
            margin: 0;
            padding: 20px;
            line-height: 1.6;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            background-color: var(--primary-color);
            color: white;
            padding: 15px 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        h1 {
            margin: 0;
            font-size: 24px;
        }
        
        .breadcrumb {
            background-color: var(--card-color);
            padding: 10px 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            border: 1px solid var(--border-color);
        }
        
        .breadcrumb a {
            color: var(--primary-color);
            text-decoration: none;
        }
        
        .breadcrumb a:hover {
            text-decoration: underline;
        }
        
        .file-list {
            background-color: var(--card-color);
            border-radius: 5px;
            border: 1px solid var(--border-color);
            overflow: hidden;
        }
        
        .file-list-header {
            background-color: #f0f0f0;
            padding: 12px 20px;
            font-weight: bold;
            border-bottom: 1px solid var(--border-color);
            display: grid;
            grid-template-columns: 1fr 150px 100px;
        }
        
        .file-item {
            padding: 12px 20px;
            border-bottom: 1px solid var(--border-color);
            display: grid;
            grid-template-columns: 1fr 150px 100px;
            align-items: center;
        }
        
        .file-item:last-child {
            border-bottom: none;
        }
        
        .file-item:hover {
            background-color: #f9f9f9;
        }
        
        .file-name {
            display: flex;
            align-items: center;
        }
        
        .file-icon {
            margin-right: 10px;
            color: var(--primary-color);
        }
        
        .file-link {
            color: var(--text-color);
            text-decoration: none;
            display: flex;
            align-items: center;
        }
        
        .file-link:hover {
            color: var(--primary-color);
        }
        
        .file-size {
            color: #666;
        }
        
        .file-actions {
            display: flex;
            justify-content: flex-end;
        }
        
        .download-btn {
            background-color: var(--primary-color);
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            text-decoration: none;
            display: inline-block;
        }
        
        .download-btn:hover {
            background-color: var(--secondary-color);
        }
        
        .login-container {
            max-width: 400px;
            margin: 100px auto;
            background-color: var(--card-color);
            padding: 30px;
            border-radius: 5px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 500;
        }
        
        .form-group input {
            width: 100%;
            padding: 10px;
            border: 1px solid var(--border-color);
            border-radius: 4px;
            font-size: 16px;
        }
        
        .btn-submit {
            background-color: var(--primary-color);
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            width: 100%;
        }
        
        .btn-submit:hover {
            background-color: var(--secondary-color);
        }
        
        .error-message {
            color: #e74c3c;
            margin-top: 20px;
            text-align: center;
        }
        
        .disk-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .disk-item {
            background-color: var(--card-color);
            border: 1px solid var(--border-color);
            border-radius: 5px;
            padding: 20px;
            text-align: center;
            transition: transform 0.2s;
        }
        
        .disk-item:hover {
            transform: translateY(-5px);
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }
        
        .disk-icon {
            font-size: 40px;
            color: var(--primary-color);
            margin-bottom: 10px;
        }
        
        .disk-name {
            font-weight: bold;
            margin-bottom: 5px;
        }
        
        .disk-info {
            color: #666;
            font-size: 14px;
        }
        
        .back-link {
            display: inline-block;
            margin-bottom: 20px;
            color: var(--primary-color);
            text-decoration: none;
        }
        
        .back-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Secure File Server</h1>
        </header>
"""

LOGIN_TEMPLATE = """
        <div class="login-container">
            <form method="post" action="/login">
                <div class="form-group">
                    <label for="password">Secret Key:</label>
                    <input type="password" id="password" name="password" required>
                </div>
                <button type="submit" class="btn-submit">Login</button>
                {error_message}
            </form>
        </div>
    </div>
</body>
</html>
"""

HTML_FOOTER = """
    </div>
</body>
</html>
"""

def get_local_ip():
    """
    Get the local IP address of the machine.
    """
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception as e:
        print(f"Error getting IP address: {e}")
        return "127.0.0.1"  # Fallback to localhost

def get_available_drives():
    """
    Get all available drives on the system.
    Returns a list of (drive_letter, drive_name) tuples.
    """
    if platform.system() == "Windows":
        import ctypes
        
        drives = []
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        
        for letter in string.ascii_uppercase:
            if bitmask & 1:
                drive_path = f"{letter}:\\"
                try:
                    drive_type = ctypes.windll.kernel32.GetDriveTypeW(drive_path)
                    # 3 is DRIVE_FIXED, 2 is DRIVE_REMOVABLE
                    if drive_type in [2, 3]:
                        drive_name = f"{letter}: Drive"
                        # Try to get volume name
                        try:
                            import win32api
                            volume_info = win32api.GetVolumeInformation(drive_path)
                            if volume_info[0]:  # If volume name exists
                                drive_name = f"{letter}: {volume_info[0]}"
                        except:
                            pass
                        drives.append((drive_path, drive_name))
                except:
                    pass
            bitmask >>= 1
        return drives
    else:  # Unix-like systems
        # For Unix-like systems, we'll just show the root directory
        return [("/", "Root")]

def human_readable_size(size_bytes):
    """
    Convert size in bytes to a human-readable format.
    """
    if size_bytes == 0:
        return "0B"
    
    size_names = ("B", "KB", "MB", "GB", "TB", "PB")
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def generate_ssl_cert():
    """
    Generate a self-signed SSL certificate if it doesn't exist.
    """
    if not (os.path.exists(SSL_CERT_FILE) and os.path.exists(SSL_KEY_FILE)):
        print("Generating self-signed SSL certificate...")
        from OpenSSL import crypto
        
        # Create a key pair
        k = crypto.PKey()
        k.generate_key(crypto.TYPE_RSA, 2048)
        
        # Create a self-signed cert
        cert = crypto.X509()
        cert.get_subject().C = "US"
        cert.get_subject().ST = "State"
        cert.get_subject().L = "City"
        cert.get_subject().O = "Organization"
        cert.get_subject().OU = "Organizational Unit"
        cert.get_subject().CN = socket.gethostname()
        cert.set_serial_number(1000)
        cert.gmtime_adj_notBefore(0)
        cert.gmtime_adj_notAfter(10*365*24*60*60)  # 10 years
        cert.set_issuer(cert.get_subject())
        cert.set_pubkey(k)
        cert.sign(k, 'sha256')
        
        # Write certificate and key to files
        with open(SSL_CERT_FILE, "wb") as f:
            f.write(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
        
        with open(SSL_KEY_FILE, "wb") as f:
            f.write(crypto.dump_privatekey(crypto.FILETYPE_PEM, k))
        
        print(f"SSL certificate generated: {SSL_CERT_FILE}, {SSL_KEY_FILE}")

class SecureHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """
    Custom HTTP request handler with authentication and custom directory listing.
    """
    def __init__(self, *args, **kwargs):
        self.authenticated_sessions = kwargs.pop('authenticated_sessions', set())
        super().__init__(*args, **kwargs)
    
    def get_session_id(self):
        """
        Get the session ID from cookies.
        """
        cookies = self.headers.get('Cookie')
        if cookies:
            for cookie in cookies.split(';'):
                name, value = cookie.strip().split('=', 1)
                if name == 'session_id':
                    return value
        return None
    
    def is_authenticated(self):
        """
        Check if the current request is authenticated.
        """
        session_id = self.get_session_id()
        return session_id in self.authenticated_sessions
    
    def do_GET(self):
        """
        Handle GET requests.
        """
        # Check authentication
        if not self.is_authenticated():
            self.send_login_page()
            return
        
        # Special case for root path
        if self.path == '/' or self.path == '/index.html':
            self.send_drives_listing()
            return
        
        # Handle normal file requests
        parsed_path = urllib.parse.urlparse(self.path)
        path = urllib.parse.unquote(parsed_path.path)
        
        # Check if path starts with /drive/
        if path.startswith('/drive/'):
            drive_path = path[7:]  # Remove /drive/ prefix
            if os.path.isdir(drive_path):
                self.send_directory_listing(drive_path)
                return
            elif os.path.isfile(drive_path):
                self.path = f"/raw{path}"  # Modify path to use raw handler
        
        if path.startswith('/raw/drive/'):
            file_path = path[10:]  # Remove /raw/drive/ prefix
            if os.path.isfile(file_path):
                self.send_file(file_path)
                return
        
        # If we get here, use the default handler
        super().do_GET()
    
    def do_POST(self):
        """
        Handle POST requests.
        """
        if self.path == '/login':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            parsed_data = urllib.parse.parse_qs(post_data)
            
            if 'password' in parsed_data and parsed_data['password'][0] == SECRET_KEY:
                # Generate a session ID
                session_id = ''.join(random.choices(string.ascii_letters + string.digits, k=32))
                self.authenticated_sessions.add(session_id)
                
                # Send a redirect with a cookie
                self.send_response(303)  # See Other
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', f'session_id={session_id}; Path=/; HttpOnly; SameSite=Strict')
                self.end_headers()
            else:
                # Authentication failed
                self.send_login_page(error=True)
        else:
            self.send_error(404)
    
    def send_login_page(self, error=False):
        """
        Send the login page.
        """
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        error_message = '<div class="error-message">Invalid secret key. Please try again.</div>' if error else ''
        content = HTML_HEADER + LOGIN_TEMPLATE.format(error_message=error_message)
        
        self.wfile.write(content.encode())
    
    def send_drives_listing(self):
        """
        Send a listing of available drives.
        """
        drives = get_available_drives()
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        content = HTML_HEADER
        content += '<h2>Available Drives</h2>'
        content += '<div class="disk-list">'
        
        for drive_path, drive_name in drives:
            # Get drive info
            try:
                total, used, free = self.get_disk_usage(drive_path)
                usage_percent = (used / total) * 100 if total > 0 else 0
                free_space = human_readable_size(free)
                total_space = human_readable_size(total)
            except:
                free_space = "Unknown"
                total_space = "Unknown"
                usage_percent = 0
            
            content += f'''
            <a href="/drive/{html.escape(drive_path)}" class="disk-item">
                <div class="disk-icon">💾</div>
                <div class="disk-name">{html.escape(drive_name)}</div>
                <div class="disk-info">{free_space} free of {total_space}</div>
                <div class="disk-info">{usage_percent:.1f}% used</div>
            </a>
            '''
        
        content += '</div>'
        content += HTML_FOOTER
        
        self.wfile.write(content.encode())
    
    def get_disk_usage(self, path):
        """
        Get disk usage statistics.
        Returns (total, used, free) in bytes.
        """
        if platform.system() == "Windows":
            import ctypes
            free_bytes = ctypes.c_ulonglong(0)
            total_bytes = ctypes.c_ulonglong(0)
            available_bytes = ctypes.c_ulonglong(0)
            
            ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(path),
                ctypes.pointer(available_bytes),
                ctypes.pointer(total_bytes),
                ctypes.pointer(free_bytes)
            )
            
            return (total_bytes.value, total_bytes.value - free_bytes.value, free_bytes.value)
        else:
            import shutil
            usage = shutil.disk_usage(path)
            return usage
    
    def send_directory_listing(self, path):
        """
        Send a custom directory listing.
        """
        try:
            list_dir = os.listdir(path)
        except PermissionError:
            self.send_error(403, "Permission denied")
            return
        except FileNotFoundError:
            self.send_error(404, "Directory not found")
            return
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        
        # Create breadcrumb navigation
        parts = path.split(os.sep)
        breadcrumb = '<div class="breadcrumb">'
        
        # Add root link
        breadcrumb += '<a href="/">Home</a>'
        
        # Build the path incrementally for each part
        current_path = ''
        for i, part in enumerate(parts):
            if not part:  # Skip empty parts
                continue
                
            if i == 0 and part.endswith(':'):  # This is a Windows drive letter
                current_path = part + os.sep
            else:
                current_path = os.path.join(current_path, part)
            
            # Add separator and link
            breadcrumb += f' / <a href="/drive/{html.escape(current_path)}">{html.escape(part)}</a>'
        
        breadcrumb += '</div>'
        
        content = HTML_HEADER + breadcrumb
        
        # Directory listing
        content += '<div class="file-list">'
        content += '<div class="file-list-header">'
        content += '<div>Name</div>'
        content += '<div>Size</div>'
        content += '<div>Actions</div>'
        content += '</div>'
        
        # Sort entries: directories first, then files
        entries = []
        for name in list_dir:
            full_path = os.path.join(path, name)
            is_dir = os.path.isdir(full_path)
            try:
                size = os.path.getsize(full_path) if not is_dir else 0
            except:
                size = 0
            entries.append((name, full_path, is_dir, size))
        
        # Sort by directory first, then by name
        entries.sort(key=lambda x: (not x[2], x[0].lower()))
        
        # Add parent directory link if not at root
        if path != '/' and not (platform.system() == "Windows" and len(path) <= 3):  # Not root or drive root
            parent_dir = os.path.dirname(path)
            content += f'''
            <div class="file-item">
                <div class="file-name">
                    <a href="/drive/{html.escape(parent_dir)}" class="file-link">
                        <span class="file-icon">📁</span>..
                    </a>
                </div>
                <div class="file-size"></div>
                <div class="file-actions"></div>
            </div>
            '''
        
        # Add entries
        for name, full_path, is_dir, size in entries:
            icon = "📁" if is_dir else "📄"
            size_str = "" if is_dir else human_readable_size(size)
            
            # Create the download button for files
            download_btn = ""
            if not is_dir:
                download_btn = f'<a href="/raw{self.path}/{html.escape(name)}" class="download-btn" download>Download</a>'
            
            content += f'''
            <div class="file-item">
                <div class="file-name">
                    <a href="/drive/{html.escape(full_path)}" class="file-link">
                        <span class="file-icon">{icon}</span>{html.escape(name)}
                    </a>
                </div>
                <div class="file-size">{size_str}</div>
                <div class="file-actions">{download_btn}</div>
            </div>
            '''
        
        content += '</div>'
        content += HTML_FOOTER
        
        self.wfile.write(content.encode())
    
    def send_file(self, path):
        """
        Send a file to the client.
        """
        try:
            f = open(path, 'rb')
        except:
            self.send_error(404, "File not found")
            return
        
        try:
            fs = os.fstat(f.fileno())
            
            # Send headers
            self.send_response(200)
            
            # Determine content type
            content_type = self.guess_type(path)
            self.send_header("Content-type", content_type)
            self.send_header("Content-Length", str(fs[6]))
            
            # Add Content-Disposition header for download
            filename = os.path.basename(path)
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            
            self.end_headers()
            
            # Send the file content
            self.copyfile(f, self.wfile)
        finally:
            f.close()

def start_server(port=DEFAULT_PORT):
    """
    Start an HTTPS server on the specified port.
    """
    # Generate SSL certificate if needed
    try:
        generate_ssl_cert()
    except Exception as e:
        print(f"Warning: Could not generate SSL certificate: {e}")
        print("Server will run in HTTP mode (not secure).")
        use_ssl = False
    else:
        use_ssl = True
    
    # Get the local IP address
    ip_address = get_local_ip()
    
    # Create a set to store authenticated sessions
    authenticated_sessions = set()
    
    # Create the handler with authenticated_sessions
    handler = partial(SecureHTTPRequestHandler, authenticated_sessions=authenticated_sessions)
    
    try:
        # Create the server
        httpd = socketserver.TCPServer(("0.0.0.0", port), handler)
        
        # Wrap with SSL if available
        if use_ssl and os.path.exists(SSL_CERT_FILE) and os.path.exists(SSL_KEY_FILE):
            httpd.socket = ssl.wrap_socket(
                httpd.socket,
                keyfile=SSL_KEY_FILE,
                certfile=SSL_CERT_FILE,
                server_side=True
            )
            protocol = "https"
        else:
            protocol = "http"
        
        print(f"\nServer started at:")
        print(f"{protocol}://{ip_address}:{port}/")
        print(f"\nSecret key: {SECRET_KEY}")
        print("\nPress Ctrl+C to stop the server...\n")
        
        # Start the server
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\nError: Port {port} is already in use. Try a different port.")
        else:
            print(f"\nError starting server: {e}")

def main():
    """
    Main function to parse arguments and start the server.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Secure HTTP File Server")
    parser.add_argument("-p", "--port", type=int, default=DEFAULT_PORT,
                        help=f"Port to run the server on (default: {DEFAULT_PORT})")
    
    args = parser.parse_args()
    
    # Check for required modules
    try:
        import OpenSSL
    except ImportError:
        print("Warning: pyOpenSSL module not found. Installing it...")
        import subprocess
        try:
            subprocess.check_call(["pip", "install", "pyOpenSSL"])
            print("pyOpenSSL installed successfully.")
        except Exception as e:
            print(f"Error installing pyOpenSSL: {e}")
            print("Please install it manually: pip install pyOpenSSL")
            print("Continuing without SSL...")
    
    if platform.system() == "Windows":
        try:
            import win32api
        except ImportError:
            print("Warning: pywin32 module not found. Installing it...")
            import subprocess
            try:
                subprocess.check_call(["pip", "install", "pywin32"])
                print("pywin32 installed successfully.")
            except Exception as e:
                print(f"Error installing pywin32: {e}")
                print("Please install it manually: pip install pywin32")
                print("Some drive information may not be available.")
    
    start_server(args.port)

if __name__ == "__main__":
    main()