import socket
import threading
from datetime import datetime

host = "127.0.0.1"
port = 33009    

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((host, port))
server.listen()

clients = {}
admin = None 

print("Server started. Waiting for clients...")

def broadcast(message):
    for client in clients:
        client.send(message)

def handle_client(client):
    global admin
    username = clients[client]

    while True:
        try:
            msg = client.recv(1024).decode()

            if msg.strip() == "/users":
                user_list = ", ".join(clients.values())
                response = f"Online users: {user_list}"
                client.send(response.encode())

            elif msg.strip().startswith("/kick "):
                if username == admin:
                    target_username = msg.strip().split(" ", 1)[1]
                    
                    target_client = None
                    for c, u in clients.items():
                        if u == target_username:
                            target_client = c
                            break
                    
                    if target_client:
                        target_client.send("You are kicked by the admin.".encode())
                        target_client.close()
                        
                        del clients[target_client]
                        
                        time = datetime.now().strftime("%H:%M:%S")
                        kick_msg = f"[{time}] {target_username} was kicked by {admin}"
                        broadcast(kick_msg.encode())
                    else:
                        client.send("User not found.".encode())
                else:
                    client.send("Only the admin can use this command.".encode())
            
            else:
                time = datetime.now().strftime("%H:%M:%S")
                full_msg = f"[{time}] {username}: {msg}"
                broadcast(full_msg.encode())

        except:

            if client in clients:
                del clients[client]
                
                time = datetime.now().strftime("%H:%M:%S")
                leave_msg = f"[{time}] {username} left the chat"
                broadcast(leave_msg.encode())
            
            client.close()
            break

while True:
    client, address = server.accept()

    client.send("USERNAME".encode())
    username = client.recv(1024).decode()

    clients[client] = username

    if admin is None:
        admin = username
        admin_msg = "You are now the administrator! Use /kick username to kick users."
        client.send(admin_msg.encode())
    else:
        welcome_msg = "Welcome to the chat room!"
        client.send(welcome_msg.encode())

    time = datetime.now().strftime("%H:%M:%S")
    if username == admin:
        join_msg = f"[{time}] {username} joined the chat (ADMIN)"
    else:
        join_msg = f"[{time}] {username} joined the chat"
    broadcast(join_msg.encode())

    print(f"{username} connected from {address}")

    thread = threading.Thread(target=handle_client, args=(client,))
    thread.start()
