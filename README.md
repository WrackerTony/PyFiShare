# Secure Wi-Fi File Sharing Server

This is an enhanced Python application that allows you to share files over Wi-Fi with security features. It provides access to all disks on your computer, has a modern UI, and requires authentication.

## Features

- **Access to All Disks**: Share your entire computer's storage, not just a single directory
- **Secure Authentication**: Requires a secret key to access files
- **Encrypted Connection**: Uses HTTPS with a self-signed certificate for secure file transfers
- **Modern UI**: Clean, responsive interface with intuitive navigation
- **Download Buttons**: Easy-to-use download buttons for all files
- **Disk Usage Information**: Shows available space and usage for each drive
- **Breadcrumb Navigation**: Easy navigation through directory structure

## Requirements

- Python 3.x
- Additional Python packages (automatically installed if missing):
  - pyOpenSSL (for HTTPS support)
  - pywin32 (for Windows drive information, Windows only)

## Usage

### Basic Usage

Run the server with default settings (serves all disks on port 8443):

```
python file_server.py
```

The server will display a URL that you can share with other devices on the same network, along with the secret key.

### Advanced Usage

Specify a custom port:

```
python file_server.py --port 9000
```

## How to Access Shared Files

1. Run the server on your computer
2. Note the URL displayed (e.g., `https://192.168.1.100:8443/`)
3. On other devices connected to the same Wi-Fi network:
   - Open a web browser
   - Enter the URL in the address bar
   - Enter the secret key when prompted (default: "test123")
   - Browse and download files from your computer

### Browser Security Warning

Since the server uses a self-signed certificate, your browser may show a security warning. This is normal and you can safely proceed:

- In Chrome: Click "Advanced" and then "Proceed to [IP] (unsafe)"
- In Firefox: Click "Advanced" and then "Accept the Risk and Continue"
- In Safari: Click "Show Details" and then "visit this website"

## Stopping the Server

Press `Ctrl+C` in the terminal to stop the server.

## Security Features

- **Authentication**: Requires a secret key to access files
- **Encrypted Connection**: All data is transferred over HTTPS
- **Session Management**: Uses secure cookies for session tracking
- **Download Protection**: Files are served with proper Content-Disposition headers

## Customization

You can modify the following constants in the script:

- `DEFAULT_PORT`: Change the default port (default: 8443)

## Security Note

While this server implements basic security measures, it is still intended for use on trusted networks. The self-signed certificate provides encryption but not identity verification. Use caution when sharing sensitive information.