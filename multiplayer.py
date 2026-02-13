import socket
import threading
from utils import is_out

class MultiplayerManager:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.conn = None
        self.addr = None
        self.server_socket = None
        self.client_socket = None
        self.is_server = False
        self.running = False

    def start_server(self):
        """Start server to accept connection"""
        self.is_server = True
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        print(f"Server listening on {self.host}:{self.port}")
        self.conn, self.addr = self.server_socket.accept()
        print(f"Connected by {self.addr}")
        self.running = True

    def connect_to_server(self):
        """Connect to server as client"""
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect((self.host, self.port))
        print(f"Connected to server {self.host}:{self.port}")
        self.running = True

    def send_data(self, data):
        """Send data to the other player"""
        if self.is_server and self.conn:
            self.conn.sendall(data.encode())
        elif self.client_socket:
            self.client_socket.sendall(data.encode())

    def receive_data(self):
        """Receive data from the other player"""
        if self.is_server and self.conn:
            return self.conn.recv(1024).decode()
        elif self.client_socket:
            return self.client_socket.recv(1024).decode()
        return None

    def close(self):
        """Close sockets"""
        if self.conn:
            self.conn.close()
        if self.client_socket:
            self.client_socket.close()
        if self.server_socket:
            self.server_socket.close()
        self.running = False
