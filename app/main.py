import socket  # noqa: F401
import threading
import os
import argparse
import pathlib


def handle_client(client_socket, address):
    print(f"[NEW CONNECTION] {address} connected.")
    data = client_socket.recv(1024)
    if data:
        print(f"[{address}] Received: {data.decode()}")
        request_line = data.split()
        path = request_line[1].strip(b"/")
        print(f"Request line: {request_line}")
        print(f"Requested path: {path.decode()}")
        http_response_not_found = "HTTP/1.1 404 Not Found\r\n\r\n"
        http_response = "HTTP/1.1 200 OK\r\n\r\n"

        if path.startswith(b"echo/"):
            path = path[5:]  # Remove "echo/" prefix
            http_response = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(path)}\r\n\r\n{path.decode()}"
            client_socket.sendall(http_response.encode() + data)

        elif path.startswith(b"files/"):
            file_path = path[6:]
            local_file_path = pathlib.Path(os.curdir, file_path.decode())
            print(f"Path to file: {local_file_path}")
            try:
                with open(local_file_path, "rb") as f:
                    file_data = f.read()
                    print(f"File data: {file_data.decode()}")
                    http_response = f"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: {len(file_data)}\r\n\r\n{file_data.decode()}"
                    client_socket.sendall(http_response.encode())
            except FileNotFoundError:
                client_socket.sendall(http_response_not_found.encode())

        elif path.startswith(b"user-agent"):
            user_agent = b""
            for line in data.split(b"\r\n"):
                if line.lower().startswith(b"user-agent:"):
                    user_agent = line[len(b"user-agent:") :].strip()
                    break
            http_response = f"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: {len(user_agent)}\r\n\r\n{user_agent.decode()}"
            print(f"Response: {http_response}")
            client_socket.sendall(http_response.encode())

        elif path != b"/" and path != b"":
            print(f"Unknown path: {path}")
            client_socket.sendall(http_response_not_found.encode())

        else:
            print(f"Serving path: {path}")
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
