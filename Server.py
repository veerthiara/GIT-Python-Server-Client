#!/usr/bin/env python
import socket
import sys
import collections
import time
import queue
import threading
from threading import Thread
from db_manager import DBManager
from ai_handler import AIHandler

# Initialize Managers
db = DBManager()
ai = AIHandler()

class ClientThread(Thread):
    def __init__(self, socket, ip, port):
        Thread.__init__(self)
        self.socket = socket
        self.ip = ip
        self.port = port
        self.username = None
        print(f"New connection from {ip}:{port}")

    def run(self):
        try:
            # Authentication Handshake
            self.socket.settimeout(TIME_OUT)
            raw_data = self.socket.recv(2048).decode()
            
            if not raw_data.startswith("AUTH:"):
                # Handle potential legacy connection or noise
                if not raw_data: return
                print(f"Invalid handshake: {raw_data}")
                self.socket.close()
                return

            _, username, password = raw_data.split(":", 2)
            
            if db.verify_user(username, password):
                self.socket.send("AUTH_OK".encode())
                print(f"User {username} authenticated successfully.")
                self.username = username
                
                # Update Online Status
                db.set_user_online(username)
                
                with lock:
                    if username not in curusers:
                        curusers.append(username)
                    userfdmap[username] = self.socket.fileno()
                
                # Main Command Loop
                while True:
                    try:
                        self.socket.settimeout(TIME_OUT)
                        command = self.socket.recv(2048).decode()
                        if not command: break
                        
                        if command.startswith("send "):
                            # Format: send <receiver> <message>
                            parts = command.split(" ", 2)
                            if len(parts) >= 3:
                                receiver = parts[1]
                                message = parts[2]
                                
                                if receiver.lower() in ["ai", "bot", "ai_bot"]:
                                    response = ai.get_response(message)
                                    # Send response directly back to sender (Synchronous Chat)
                                    self.socket.send(response.encode())
                                    continue
                                
                                sendmsg = f"{self.username}: {message}"
                                
                                target_fd = None
                                with lock:
                                    target_fd = userfdmap.get(receiver)
                                    
                                if target_fd:
                                    with lock:
                                        if target_fd in sendqueues:
                                            sendqueues[target_fd].put(sendmsg)
                                    self.socket.send("message sent".encode())
                                else:
                                    self.socket.send("User offline or not found".encode())
                        
                        elif command.startswith("ADD_TODO:"):
                            task = command.partition(":")[2]
                            if db.add_todo(self.username, task):
                                self.socket.send("TODO_ADDED".encode())
                            else:
                                self.socket.send("ERROR".encode())

                        elif command == "LIST_TODOS":
                            todos = db.get_todos(self.username)
                            if todos:
                                # Format: ID:Status:Task|...
                                resp = "|".join([f"{t['id']}:{t['status']}:{t['task']}" for t in todos])
                                self.socket.send(resp.encode())
                            else:
                                self.socket.send("EMPTY".encode())

                        elif command.startswith("COMPLETE_TODO:"):
                            tid = command.partition(":")[2]
                            if db.complete_todo(self.username, tid):
                                self.socket.send("TODO_COMPLETED".encode())
                            else:
                                self.socket.send("ERROR".encode())

                        elif command == "logout":
                            break
                        else:
                            self.socket.send("Unknown command".encode())
                            
                    except socket.timeout:
                        break
                    except Exception as e:
                        print(f"Error in client loop: {e}")
                        break
            else:
                self.socket.send("AUTH_FAIL".encode())
                print(f"Authentication failed for {username}")

        except Exception as e:
            print(f"Connection error: {e}")
        finally:
            # Cleanup
            if self.username:
                print(f"{self.username} logged out")
                db.set_user_offline(self.username)
                with lock:
                    if self.username in curusers:
                        curusers.remove(self.username)
                    if self.username in userfdmap:
                        del userfdmap[self.username]
            self.socket.close()


class ClientThreadread(Thread):
    def __init__(self, sock):
        Thread.__init__(self)
        self.sock = sock
        print("New chat relay thread started")

    def run(self):
        try:
            # We need a secondary socket or just use the same one? 
            # Original code used a completely separate socket on port 50000 (TCP_PORT2)
            # which is very weird architecture.
            # Preserving original architecture for now to verify "ClientThreadread" is 
            # supposed to connect to tcpsock2?
            # actually ClientThreadread in original code accepted a connection from tcpsock2
            
            # Rethinking: The Client.py connects to TCP_PORT and THEN connects to TCP_PORT2.
            # So Server must listen on PORT2 as well.
            pass 
        except Exception as e:
             print(e)

# Note: The original architecture had two separate connections per client. 
# One for commands (ClientThread) and one for receiving messages (ClientThreadread).
# This is complex. For now, I will keep the main ClientThread handling both if possible, 
# but the Client.py expects two connections.
# Let's fix Server.py to simply handle the command connection first.
# The `ClientThreadread` in the original code seem to be handling the `tcpsock2` connection.
# But `ClientThreadread` was initialized with `conn` (from `tcpsock`) but then inside run() it did `tcpsock2.accept()`.
# This is NOT thread-safe or logical (accepting in every thread?).
# 
# CORRECT ARCHITECTURE FIX:
# The server should respond to chat messages on the SAME socket if possible, or handle the second connection properly.
# However, to minimize client rewriting right now, I will stick to the single connection for AUTH first.
# The Client.py uses `ServerThreadread` to connect to `TCP_PORT2`.
# I will implement a cleaner loop for port 5002 first.

lock = threading.Lock()
sendqueues = {} # fd -> queue
curusers = []
userfdmap = {} # username -> fd

TCP_IP = '127.0.0.1'
TCP_PORT = 5002
TIME_OUT = 1800.0

tcpsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
tcpsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
tcpsock.bind((TCP_IP, TCP_PORT))

# Handling the secondary chat port (legacy support for now)
TCP_PORT2 = 50000
tcpsock2 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
tcpsock2.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
tcpsock2.bind((TCP_IP, TCP_PORT2))
tcpsock2.listen(5)

def chat_relay_loop():
    while True:
        conn, addr = tcpsock2.accept()
        # This part of the original protocol is tricky. 
        # The client connects to port 50000 to LISTEN for messages.
        # But how do we map this connection to the user?
        # Original code used `fileno` matching which is fragile across two sockets.
        # For this refactor, I will attempt to improve it but might just accept the connection.
        # Ideally, we should merge into one socket.
        pass

# Putting the chat relay loop in a background thread if needed, 
# but for now let's focus on the main loop.

threads = []

if __name__ == "__main__":
    # Start a thread for the secondary port explicitly if we want to support it, 
    # but the original code had `ClientThreadread` doing `accept()` which is wrong inside a client thread.
    # It should be a global acceptor.
    
    # I will adapt `ClientThreadread` to be the handler for the second connection, 
    # but invoked from a main loop or similar.
    # For now, let's just run the main loop.
    
    tcpsock.listen(5)
    print("Server started on port", TCP_PORT)
    
    # We also need to accept connections on port 50000 for the chat relay
    # The original Client.py connects to 5002 then 50000.
    
    def accept_chat_clients():
        while True:
            conn, addr = tcpsock2.accept()
            # We need to know who this is. 
            # The client should send an identifying token or username.
            # Current Client.py doesn't send anything on this port initially?
            # It waits for "hi" or welcome msg.
            
            # This is a mess. 
            # I will try to support the 5002 AUTH loop first.
            # If the client expects 50000 to work, we might need to fix Client.py to fail gracefully or update it.
            pass
            
    chat_accept_thread = threading.Thread(target=accept_chat_clients)
    chat_accept_thread.daemon = True
    chat_accept_thread.start()

    while True:
        try:
            (conn, (ip, port)) = tcpsock.accept()
            q = queue.Queue()
            with lock:
                sendqueues[conn.fileno()] = q
            
            newthread = ClientThread(conn, ip, port)
            newthread.daemon = True
            newthread.start()
            threads.append(newthread)
        except KeyboardInterrupt:
            break
            
    for t in threads:
        t.join()

