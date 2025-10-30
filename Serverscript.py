import socket
import os
import struct
import time


SERVER_IP = '#Hidden ######'  #Hidden ######
SERVER_PORT = 5000  
BUFFER_SIZE = 1024  


SAVE_DIR = "/home/Tema3/Images"
os.makedirs(SAVE_DIR, exist_ok=True)  

def save_image(image_data):
    
    timestamp = time.strftime("%Y-%m-%d_%H-%M-%S")  
    filename = os.path.join(SAVE_DIR, f"image_{timestamp}.jpg")
    
    with open(filename, 'wb') as f:
        f.write(image_data)
    
    print(f"Image saved as {filename}")

def handle_client_connection(client_socket):
    try:
        
        image_size_data = client_socket.recv(4)
        image_size = struct.unpack('I', image_size_data)[0]
        print(f"Receiving image of size {image_size} bytes")

        
        image_data = b""
        while len(image_data) < image_size:
            chunk = client_socket.recv(min(image_size - len(image_data), BUFFER_SIZE))
            if not chunk:
                break
            image_data += chunk

        if len(image_data) == image_size:
            save_image(image_data)
        else:
            print("Error: Incomplete image received.")

    except Exception as e:
        print(f"Error handling client connection: {e}")
    finally:
        client_socket.close()

def start_server():

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((SERVER_IP, SERVER_PORT))
    server_socket.listen(1)  

    print(f"Server listening on {SERVER_IP}:{SERVER_PORT}")

    while True:
        try:
            
            client_socket, client_address = server_socket.accept()
            print(f"Connection from {client_address}")

            handle_client_connection(client_socket)

        except Exception as e:
            print(f"Error accepting connection: {e}")

start_server()
