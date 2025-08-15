import threading
import socket
import json
import time
import logging
from queue import Queue
from config.settings import AppConfig

class ConnectionManager:
    def __init__(self, processor):
        self.processor = processor
        self.clients = {}
        self.heartbeats = {}
        self.server_socket = None
        self.running = False
        self.client_id_counter = 0
        self.message_queue = Queue()
        
    def start_server(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((AppConfig.SERVER_HOST, AppConfig.SERVER_PORT))
        self.server_socket.listen(AppConfig.MAX_CONNECTIONS)
        self.running = True
        
        # Start listener thread
        threading.Thread(target=self._accept_connections, daemon=True).start()
        
        # Start heartbeat thread
        threading.Thread(target=self._heartbeat_checker, daemon=True).start()
        
        # Start message dispatcher
        threading.Thread(target=self._dispatch_messages, daemon=True).start()
        
        logging.info(f"Server started on {AppConfig.SERVER_HOST}:{AppConfig.SERVER_PORT}")
    
    def _accept_connections(self):
        while self.running:
            try:
                client_socket, addr = self.server_socket.accept()
                client_id = self._generate_client_id()
                self.clients[client_id] = client_socket
                self.heartbeats[client_id] = time.time()
                
                threading.Thread(
                    target=self._handle_client,
                    args=(client_id, client_socket),
                    daemon=True
                ).start()
                
                logging.info(f"New connection from {addr} (ID: {client_id})")
            except Exception as e:
                logging.error(f"Connection error: {str(e)}")
    
    def _handle_client(self, client_id, client_socket):
        try:
            while self.running:
                data = client_socket.recv(4096)
                if not data:
                    break
                    
                # Process messages (heartbeat or commands)
                try:
                    message = json.loads(data.decode())
                    if message.get('type') == 'heartbeat':
                        self.heartbeats[client_id] = time.time()
                    elif message.get('type') == 'stream_config':
                        self.processor.update_config(client_id, message['config'])
                except:
                    pass
        except Exception as e:
            logging.error(f"Client error: {str(e)}")
        finally:
            self._disconnect_client(client_id)
    
    def send_to_client(self, client_id, message):
        """Queue message for delivery to client"""
        self.message_queue.put((client_id, message))
    
    def _dispatch_messages(self):
        while self.running:
            try:
                client_id, message = self.message_queue.get(timeout=1)
                if client_id in self.clients:
                    try:
                        json_message = json.dumps(message).encode()
                        self.clients[client_id].sendall(json_message)
                    except Exception as e:
                        logging.error(f"Send error: {str(e)}")
                        self._disconnect_client(client_id)
            except queue.Empty:
                continue
    
    def _heartbeat_checker(self):
        while self.running:
            time.sleep(AppConfig.HEARTBEAT_INTERVAL)
            current_time = time.time()
            for client_id, last_beat in list(self.heartbeats.items()):
                if current_time - last_beat > AppConfig.HEARTBEAT_INTERVAL * 3:
                    logging.warning(f"Client {client_id} heartbeat timeout")
                    self._disconnect_client(client_id)
    
    def _disconnect_client(self, client_id):
        if client_id in self.clients:
            try:
                self.clients[client_id].close()
            except:
                pass
            del self.clients[client_id]
            if client_id in self.heartbeats:
                del self.heartbeats[client_id]
            logging.info(f"Client {client_id} disconnected")
    
    def _generate_client_id(self):
        self.client_id_counter += 1
        return f"client_{self.client_id_counter}"
    
    def stop_server(self):
        self.running = False
        for client_id in list(self.clients.keys()):
            self._disconnect_client(client_id)
        if self.server_socket:
            self.server_socket.close()