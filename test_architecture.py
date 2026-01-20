import socket
import time

def test_auth():
    TCP_IP = '127.0.0.1'
    TCP_PORT = 5002
    BUFFER_SIZE = 1024

    print("Attempting to connect to server...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((TCP_IP, TCP_PORT))
        
        # Test 1: Valid Auth
        print("Sending Valid Credentials...")
        s.send("AUTH:test:test".encode())
        data = s.recv(BUFFER_SIZE).decode()
        if data == "AUTH_OK":
            print("PASS: Valid Auth Success")
        else:
            print(f"FAIL: Valid Auth returned {data}")
            
        s.close()
        
        # Test 2: Invalid Auth
        print("Sending Invalid Credentials...")
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        s.connect((TCP_IP, TCP_PORT))
        s.send("AUTH:test:wrongpass".encode())
        data = s.recv(BUFFER_SIZE).decode()
        if data == "AUTH_FAIL":
            print("PASS: Invalid Auth Rejected")
        else:
            print(f"FAIL: Invalid Auth returned {data}")
            
        s.close()
        
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_auth()
