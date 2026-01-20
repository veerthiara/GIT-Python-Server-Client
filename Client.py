#!/usr/bin/env python
import sys
import socket
import time
import threading
from threading import Thread
import tkinter as tk
from tkinter import ttk, messagebox
import queue

TCP_IP = '127.0.0.1' 
TCP_PORT = 5002
TCP_PORT2 = 50000
BUFFER_SIZE = 4096

# Global state
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
q = queue.Queue()
gui_instance = None # Reference for async updates if needed

class ServerThread(Thread):
    def __init__(self, socket):
        Thread.__init__(self)
        self.socket = socket

    def run(self):
        print("ServerThread (Sender) Started")
        while True:
            command = q.get()
            try:
                if isinstance(command, str):
                    self.socket.send(command.encode())
                    ack = self.socket.recv(BUFFER_SIZE).decode()
                    print(f"Server Ack: {ack}")
                    
                    # Handle AI Response (starts with "AI")
                    if ack.startswith("AI") and gui_instance:
                         # Schedule UI update in main thread
                         gui_instance.clientwin.after(0, lambda a=ack: gui_instance.display_message("AI_Bot", a))
                         
            except Exception as e:
                print(f"Send error: {e}")
                break

class ServerThreadread(Thread):
    # Handles ASYNC messages (Chat relay)
    def __init__(self, socket):
        Thread.__init__(self)
        self.socket = socket

    def run(self):
        pass

class clientchatwindows():
    def __init__(self):
        pass

    def code(self, username):
        global gui_instance
        gui_instance = self # Register instance
        
        self.username = username
        self.clientwin = tk.Tk()
        self.clientwin.title(f"AI Todo Chatbot - {username}")
        self.clientwin.geometry("600x500")
        
        # Tabs
        self.notebook = ttk.Notebook(self.clientwin)
        self.notebook.pack(expand=True, fill='both')
        
        # Chat Tab
        self.chat_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.chat_frame, text='Chat')
        self._setup_chat_tab()
        
        # Todo Tab
        self.todo_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.todo_frame, text='Todo List')
        self._setup_todo_tab()
        
        self.clientwin.protocol('WM_DELETE_WINDOW', self.on_close)
        self.clientwin.mainloop()

    def _setup_chat_tab(self):
        # Chat Display
        self.chat_list = tk.Listbox(self.chat_frame)
        self.chat_list.pack(expand=True, fill='both', padx=5, pady=5)
        
        # Input Area
        input_frame = ttk.Frame(self.chat_frame)
        input_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(input_frame, text="To:").pack(side='left')
        self.chat_to = ttk.Entry(input_frame, width=10)
        self.chat_to.pack(side='left', padx=5)
        
        self.chat_msg = ttk.Entry(input_frame)
        self.chat_msg.pack(side='left', expand=True, fill='x', padx=5)
        
        btn = ttk.Button(input_frame, text="Send", command=self.send_chat)
        btn.pack(side='left')

    def _setup_todo_tab(self):
        # Controls
        control_frame = ttk.Frame(self.todo_frame)
        control_frame.pack(fill='x', padx=5, pady=5)
        
        self.todo_entry = ttk.Entry(control_frame)
        self.todo_entry.pack(side='left', expand=True, fill='x', padx=5)
        
        add_btn = ttk.Button(control_frame, text="Add Task", command=self.add_todo)
        add_btn.pack(side='left')
        
        refresh_btn = ttk.Button(control_frame, text="Refresh", command=self.refresh_todos)
        refresh_btn.pack(side='left')
        
        # List
        self.todo_list = tk.Listbox(self.todo_frame)
        self.todo_list.pack(expand=True, fill='both', padx=5, pady=5)
        
        # Actions
        action_frame = ttk.Frame(self.todo_frame)
        action_frame.pack(fill='x', padx=5, pady=5)
        
        complete_btn = ttk.Button(action_frame, text="Mark Completed", command=self.complete_todo)
        complete_btn.pack(side='left', expand=True)

        # Initial Refresh
        self.clientwin.after(1000, self.refresh_todos)

    def send_chat(self):
        to = self.chat_to.get()
        msg = self.chat_msg.get()
        if to and msg:
            cmd = f"send {to} {msg}"
            q.put(cmd)
            self.chat_list.insert(tk.END, f"Me -> {to}: {msg}")
            self.chat_msg.delete(0, tk.END)

    def add_todo(self):
        task = self.todo_entry.get()
        if task:
            # Synchronous call for Todo (Bypassing Queue for immediate feedback)
            try:
                s.send(f"ADD_TODO:{task}".encode())
                ack = s.recv(BUFFER_SIZE).decode()
                if ack == "TODO_ADDED":
                    self.todo_entry.delete(0, tk.END)
                    self.refresh_todos()
                else:
                    messagebox.showerror("Error", f"Failed to add todo: {ack}")
            except Exception as e:
                print(f"Error: {e}")

    def refresh_todos(self):
        try:
            s.send("LIST_TODOS".encode())
            resp = s.recv(BUFFER_SIZE).decode()
            
            self.todo_list.delete(0, tk.END)
            if resp == "EMPTY":
                return
            
            # Parse ID:Status:Task|...
            tasks = resp.split("|")
            for t in tasks:
                if ":" in t:
                    tid, status, task = t.split(":", 2)
                    display = f"[{status.upper()}] {task} (ID: {tid})"
                    self.todo_list.insert(tk.END, display)
        except Exception as e:
            print(f"Error: {e}")

    def complete_todo(self):
        sel = self.todo_list.curselection()
        if not sel: return
        
        item = self.todo_list.get(sel[0])
        # Extract ID "(ID: 1)"
        try:
            tid = item.split("(ID: ")[1].strip(")")
            s.send(f"COMPLETE_TODO:{tid}".encode())
            ack = s.recv(BUFFER_SIZE).decode()
            if ack == "TODO_COMPLETED":
                self.refresh_todos()
        except:
            pass
            
    def display_message(self, sender, message):
        self.chat_list.insert(tk.END, f"{sender}: {message}")
        self.chat_list.see(tk.END)

    def on_close(self):
        try:
            q.put("logout")
        except:
            pass
        self.clientwin.destroy()
        sys.exit()

class clientcode():                                         
    def clientcodemain(self, usernamein, passwordin):
        try:
            print(f"Connecting to {TCP_IP}:{TCP_PORT}...")
            # Ensure fresh socket if retrying?
            # s is global. If clientcodemain is called, s is used.
            s.connect((TCP_IP, TCP_PORT))
            
            # Auth Handshake
            s.send(f"AUTH:{usernamein}:{passwordin}".encode())
            response = s.recv(BUFFER_SIZE).decode()
            
            if response == "AUTH_OK":
                print("Login Successful")
            else:
                print(f"Login Failed: {response}")
                s.close()
                return False

            # Start Sender Thread
            newthread = ServerThread(s)
            newthread.daemon = True
            newthread.start()
            threads.append(newthread)
            
            # Start GUI
            newmethod = clientchatwindows()
            newmethod.code(usernamein)
            return True

        except Exception as e:
            print(f"Client Error: {e}")
            return False
