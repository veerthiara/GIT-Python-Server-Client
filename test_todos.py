import socket
import time

def test_todos():
    TCP_IP = '127.0.0.1'
    TCP_PORT = 5002
    BUFFER_SIZE = 4096

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((TCP_IP, TCP_PORT))
        
        # 1. Auth first
        s.send("AUTH:test:test".encode())
        res = s.recv(BUFFER_SIZE).decode()
        print(f"Auth: {res}")
        if res != "AUTH_OK": return

        # 2. Add Todo
        print("Adding task...")
        s.send("ADD_TODO:Buy Milk".encode())
        res = s.recv(BUFFER_SIZE).decode()
        print(f"Add Result: {res}")

        # 3. List Todos
        print("Listing tasks...")
        s.send("LIST_TODOS".encode())
        res = s.recv(BUFFER_SIZE).decode()
        print(f"List Result: {res}")
        
        # Parse ID
        todo_id = None
        if "|" in res or ":" in res:
             # ID:Status:Task
             first_todo = res.split("|")[0]
             todo_id = first_todo.split(":")[0]
             print(f"Found Todo ID: {todo_id}")

        # 4. Complete Todo
        if todo_id:
            print(f"Completing task {todo_id}...")
            s.send(f"COMPLETE_TODO:{todo_id}".encode())
            res = s.recv(BUFFER_SIZE).decode()
            print(f"Complete Result: {res}")
            
        # 5. List again
        print("Listing tasks again...")
        s.send("LIST_TODOS".encode())
        res = s.recv(BUFFER_SIZE).decode()
        print(f"List Result: {res}")

        s.close()
        
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_todos()
