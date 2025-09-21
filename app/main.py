import socket  # noqa: F401


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(("localhost", 4221))
    server_socket.listen()
    print("Server is listening on port 4221...")

    while True:
        client_socket, address = server_socket.accept()
        print(f"Accepted connection from {address}")

        http_response = "HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n"

        client_socket.sendall(http_response.encode())
        client_socket.close()


if __name__ == "__main__":
    main()
