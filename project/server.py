import socket
import threading

HOST = '127.0.0.1'
PORT = 55555

clients = {}

def handle_client(client_socket, nickname):
    while True:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            
            print(f"[DEBUG] Raw message received: '{message}'")
            
            
            prefix = f"{nickname}: "
            if message.startswith(prefix):
                actual_content = message[len(prefix):] # חותך את ההתחלה
            else:
                actual_content = message

            if ':' in actual_content:
                recipient_name, content = actual_content.split(':', 1)
                recipient_name = recipient_name.strip()
                content = content.strip()

                print(f"[DEBUG] Sending from {nickname} to {recipient_name}")

                if recipient_name in clients:
                    recipient_socket = clients[recipient_name]
                    final_msg = f"{nickname} (private): {content}"
                    recipient_socket.send(final_msg.encode('utf-8'))
                else:
                    client_socket.send(f"[Server] User '{recipient_name}' not found.".encode('utf-8'))
            else:
                client_socket.send("[Server] Use format 'Name: Message'".encode('utf-8'))

        except Exception as e:
            print(f"[DEBUG] Error: {e}")
            if nickname in clients:
                del clients[nickname]
            client_socket.close()
            break

def receive():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.bind((HOST, PORT))
    except:
        print("Error: Port is busy. Close all python windows and try again.")
        return
    server.listen()
    print(f"Server is running on {HOST}:{PORT}...")

    while True:
        client, address = server.accept()
        print(f"Connected with {str(address)}")

        client.send('NICK'.encode('utf-8'))
        nickname = client.recv(1024).decode('utf-8')
        clients[nickname] = client

        print(f"Nickname '{nickname}' joined!")
        client.send('Connected! To chat, type: Name: Message'.encode('utf-8'))

        thread = threading.Thread(target=handle_client, args=(client, nickname))
        thread.start()

if __name__ == "__main__":
    receive()