import socket
import threading
#function for receiving messages 
def receiveMessage(client_socket):
    while True:
        try:
            #decode the message from client and either show it or not
            message = client_socket.recv(1024).decode()
            if not message:
                break
            else:
                print(message)
        except:
            print("Cannot receive message. Connection lost")
            break


def start_client():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('localhost', 12345))  # Connect to the server

    #small delay
    client_socket.settimeout(1)
    try:
        response = client_socket.recv(1024).decode()
        #look for the message checking if the server is full
        if "Maximum clients reached" in response:
            print(response)
            client_socket.close()
            return  # stop the client
    except socket.timeout:
        pass  # if no message let the client in
    finally:
        try:
            client_socket.settimeout(None)
        except OSError:
            pass



    thread = threading.Thread(target=receiveMessage, args=(client_socket,), daemon=True)
    thread.start()


    while True:
        message = input("Enter message to send: ")
        if message.lower() == "exit":
            client_socket.send(message.encode())
            client_socket.close()
            break
        else:
            client_socket.send(message.encode())
            print()
    

if __name__ == '__main__':
    start_client()