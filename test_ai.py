import socket

def test_ai():
    TCP_IP = '127.0.0.1'
    TCP_PORT = 5002
    BUFFER_SIZE = 4096

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((TCP_IP, TCP_PORT))
        
        # 1. Auth
        s.send("AUTH:test:test".encode())
        res = s.recv(BUFFER_SIZE).decode()
        if res != "AUTH_OK":
            print(f"Auth Failed: {res}")
            return

        # 2. Add Todo
        print("Sending message to AI_Bot...")
        s.send("send AI_Bot Hello AI".encode())
        res = s.recv(BUFFER_SIZE).decode()
        print(f"Response: {res}")
        
        if "AI" in res:
            print("PASS: AI Response received")
        else:
            print(f"FAIL: Unexpected response: {res}")

        s.close()
        
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_ai()
