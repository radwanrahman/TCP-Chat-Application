import socket
import threading

host = "127.0.0.1"
port = 33009

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((host, port))

def receive():
    while True:
        try:
            message = client.recv(1024).decode()

            if message == "USERNAME":
                username = input("Enter your username: ")
                client.send(username.encode())
            else:
                print(message)
        except:
            print("Disconnected from server")
            client.close()
            break

def send():
    while True:
        msg = input()
        
        if msg.strip() == "/exit":
            print("Leaving chat...")
            client.close()
            break
        
        client.send(msg.encode())

receive_thread = threading.Thread(target=receive)
receive_thread.start()

send_thread = threading.Thread(target=send)
send_thread.start()
