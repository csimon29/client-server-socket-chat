import socket 
import threading
from datetime import datetime
import os

#test files are saved
REPO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repo")
os.makedirs(REPO_DIR, exist_ok=True)


MAX_CLIENTS = 3 #set max clients to 3 according to assignment
#Dict to store info on the clients
clients = {}
client_count = 0
lock = threading.Lock()

def clientCommunication(client_socket, name):
    print(f"{name} has connected to the server")

    try:
        while True:
            #retreive and deocde the message
            data = client_socket.recv(1024).decode()
            if not data:
                break

            # if client types exit 
            if data.lower() == "exit":
                print(f"{name} has disconnected from the server\n")
                with lock:
                    if name in clients:
                        clients[name]["disconnectionTime"] = datetime.now()
                break

            # if client types status
            elif data.lower() == "status":
                cache = ["CACHE"]
                #If clients are yet to be disconnected change disconnected time to Active
                for client_name, entry in clients.items():
                    disconnected = (
                        entry["disconnectionTime"].strftime("%Y-%m-%d %H:%M:%S")
                        if entry["disconnectionTime"] else "Active"
                    )
                    cache.append(
                        f"{client_name} | Connection Time: {entry['connectionTime'].strftime('%Y-%m-%d %H:%M:%S')} | Disconnection Time: {disconnected}"
                    )

                status = "\n".join(cache)

                # Send to client
                client_socket.send(status.encode())

                continue
            #client types list
            elif data.lower() == "list":
                try:
                    files = os.listdir(REPO_DIR)
                    if not files:
                        message = "No files available in the repository."
                    else:
                        message = "Available files:\n" + "\n".join(files)
                except Exception as e:
                    message = f"Error accessing repository: {e}"
                client_socket.send(message.encode())
                continue
                #client starts message with get following the file name to list contents of file 
            elif data.lower().startswith("get "):
                filename = data[4:].strip()
                file_path = os.path.join(REPO_DIR, filename)
                if not os.path.isfile(file_path):
                    client_socket.send(f"ERROR: File '{filename}' can not found.".encode())
                else:
                    try:
                        with open(file_path, "rb") as f:
                            client_socket.send(f"START FILE: {filename}\n".encode())
                            while True:
                                chunk = f.read(1024)
                                if not chunk:
                                    break
                                client_socket.send(chunk)
                            client_socket.send(b"\nEND FILE\n")
                    except Exception as e:
                        client_socket.send(f"ERROR: Could not send file ({e})".encode())
                continue
                      
            # Send acknowledge back to client with ACK appended
            else:
                print(f"{name}: {data}")
                dataACK = f"{data} ACK"
                client_socket.send(dataACK.encode())

    except Exception as e:
        print(f"Error with {name}: {e}")
        
    finally:
        #record disconnect time and close session
        with lock:
            if name in clients and clients[name]["disconnectionTime"] is None:
                clients[name]["disconnectionTime"] = datetime.now()
            client_socket.close()
            print(f"{name} session has been closed.\n")
    

def start_server():
    global client_count
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('localhost', 12345))  # Bind to localhost on port 12345
    server_socket.listen(MAX_CLIENTS)
    print("Server is listening...")

    while True:
        client_socket, addr = server_socket.accept()
            #Let a client enter the server and assign a name for it according to the client count
        with lock: 
            #Check the amount of active clients
           
            active_clients = sum(1 for c in clients.values() if c["disconnectionTime"] is None)

            if active_clients >= MAX_CLIENTS: 
                # If more than the maximum clients in the server wait for a client to disconnect
                message = "Maximum clients reached. Wait for a client to disconnect"
                client_socket.send(message.encode())
                client_socket.close()
                continue

            #Add to client count and add new times to dict
            client_count += 1
            name = "Client{:02d}".format(client_count)
            clients[name] = {"connectionTime": datetime.now(), "disconnectionTime": None}
        #start thread
        thread = threading.Thread(target=clientCommunication, args=(client_socket, name), daemon=True)
        thread.start()

if __name__ == '__main__':
    start_server()