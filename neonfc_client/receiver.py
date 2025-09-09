import threading
import socket
from .protocols.internal.neonfc_pb2 import LogEntry


class Receiver(threading.Thread):
    def __init__(self, address, port, callback):
        super(Receiver, self).__init__(daemon=True)

        self.callback = callback
        self.address = address
        self.port = port
        self.running = True

        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((self.address, self.port))
        # Set socket timeout to allow graceful shutdown
        self.socket.settimeout(1.0)

    def run(self):
        while self.running:
            data, addr = self.socket.recvfrom(2048)
            self.callback(data)

    def stop(self):
        """Gracefully stop the receiver"""
        self.running = False
        try:
            self.socket.close()
        except:
            pass