import socket  # noqa: F401
import threading
import os
import argparse
import pathlib


def handle_client(client_socket, address):
    print(f"[NEW CONNECTION] {address} connected.")
    
    data = client_socket.recv(1024)
    if not data:
        return

    request_parts = data.split(b"\r\n\r\n", 1)
    request_header_lines = request_parts[0].split(b"\r\n")
    request_line = request_header_lines[0].split()
    
    method = request_line[0]
    path = request_line[1]

    http_response_not_found = "HTTP/1.1 404 Not Found\r\n\r\n"
    http_response = "HTTP/1.1 200 OK\r\n\r\n"

    if path.startswith(b"/echo/"):
        path = path[6:] 
        response = (
            f"HTTP/1.1 200 OK\r\n"
            f"Content-Type: text/plain\r\n"
            f"Content-Length: {len(path)}\r\n"
            f"\r\n"        
        ).encode() + path
        
        client_socket.sendall(response.encode() + data)

    elif path.startswith(b"/files/"):
        directory = os.curdir
        file_path = path[7:]
        local_file_path = pathlib.Path(directory, file_path.decode())

        if method == b"POST":
            body = request_parts[1]
            with open(local_file_path, "wb") as f:
                f.write(body)

            http_response_created = b"HTTP/1.1 201 Created\r\n\r\n"
            client_socket.sendall(http_response_created)

        elif method == b"GET":
            if local_file_path.exists():
                with open(local_file_path, "rb") as f:
                    file_data = f.read()

                    response = (
                        f"HTTP/1.1 200 OK\r\n"
                        f"Content-Type: application/octet-stream\r\n"
                        f"Content-Length: {len(file_data)}\r\n"
                        f"\r\n"
                    ).encode() + file_data
                    client_socket.sendall(response)
            else:
                client_socket.sendall(http_response_not_found.encode())

    elif path.startswith(b"/user-agent"):
        user_agent = b""
        for line in data.split(b"\r\n"):
            if line.lower().startswith(b"user-agent:"):
                user_agent = line[len(b"user-agent:") :].strip()
                break
        
        response = (
                    f"HTTP/1.1 200 OK\r\n"
                    f"Content-Type: text/plain\r\n"
                    f"Content-Length: {len(user_agent)}\r\n"
                    f"\r\n"
                ).encode() + user_agent
        
        client_socket.sendall(response.encode())

    elif path != b"/" and path != b"":
        client_socket.sendall(http_response_not_found.encode())

    else:
        client_socket.sendall(http_response.encode())

    client_socket.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory")
    args = parser.parse_args()
    if args.directory:
        print(f"Directory {args.directory}")
        os.chdir(args.directory)
    # AF_INET is the internet address - Internet Protocol version 4 (IPv4)
    # SOCK_STREAM is the Transmission Control Protocol (TCP)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind(("localhost", 4221))
    server.listen()
    print("Server is listening on port 4221...")

    while True:
        client_socket, address = server.accept()

        thread = threading.Thread(target=(handle_client), args=(client_socket, address))
        thread.start()

        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")


if __name__ == "__main__":
    main()
