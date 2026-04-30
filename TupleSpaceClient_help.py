import socket
import sys
import os

def main():
    if len(sys.argv) != 4:
        print("Usage: python tuple_space_client.py <server-hostname> <server-port> <input-file>")
        sys.exit(1)

    hostname = sys.argv[1]
    port = int(sys.argv[2])
    input_file_path = sys.argv[3]

    if not os.path.exists(input_file_path):
        print(f"Error: Input file '{input_file_path}' does not exist.")
        sys.exit(1)

    with open(input_file_path, 'r') as file:
        lines = file.readlines()

    # TASK 1: Create a TCP/IP socket and connect it to the server.
    # Hint: socket.socket(socket.AF_INET, socket.SOCK_STREAM) creates the socket.
    # Then call sock.connect((hostname, port)) to connect.
    sock=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((hostname, port))

    try:
        for line in lines:
            line = line.strip()
            if not line:
                continue

            parts = line.split(" ", 2)
            cmd = parts[0]
            message = ""

            # TASK 2: Build the protocol message string to send to the server.
            # Format:  "NNN X key"        for READ / GET
            #          "NNN P key value"   for PUT
            # where NNN is the total message length as a zero-padded 3-digit number,
            # X is "R" for READ and "G" for GET.
            # Hint: for READ/GET, size = 6 + len(key). For PUT, size = 7 + len(key) + len(value).
            # Reject lines with invalid format or key+" "+value > 970 chars.
                        if cmd == "READ":
                if len(parts) < 2:
                    print(f"Error: Invalid READ format in line: {line}")
                    continue
                key = parts[1]
                if len(key) > 999:
                    print(f"Error: Key too long in line: {line}")
                    continue
                size = 6 + len(key)  # "NNN R " + key
                message = f"{size:03d} R {key}"

            elif cmd == "GET":
                if len(parts) < 2:
                    print(f"Error: Invalid GET format in line: {line}")
                    continue
                key = parts[1]
                if len(key) > 999:
                    print(f"Error: Key too long in line: {line}")
                    continue
                size = 6 + len(key)  # "NNN G " + key
                message = f"{size:03d} G {key}"

            elif cmd == "PUT":
                if len(parts) < 3:
                    print(f"Error: Invalid PUT format in line: {line}")
                    continue
                key = parts[1]
                value = parts[2]
                if len(key) > 999 or len(value) > 999:
                    print(f"Error: Key or value too long in line: {line}")
                    continue
                if len(key + " " + value) > 970:
                    print(f"Error: Combined key-value too long in line: {line}")
                    continue
                size = 7 + len(key) + len(value)  # "NNN P " + key + " " + value
                message = f"{size:03d} P {key} {value}"

            else:
                print(f"Error: Unknown command in line: {line}")
                continue

            # TASK 3: Send the message to the server, then receive the response.
            # - Send:    sock.sendall(message.encode())
            # - Receive: first read 3 bytes to get the response size (like the server does).
            #            Then read the remaining (size - 3) bytes to get the response body.
            sock.sendall(message.encode())
            response_header = b""
            while len(response_header) < 3:
                chunk = sock.recv(3 - len(response_header))
                if not chunk:
                    raise socket.error("Connection closed by server")
                response_header += chunk

            response_size = int(response_header.decode())
            response_body = b""
            remaining = response_size - 3
            while len(response_body) < remaining:
                chunk = sock.recv(remaining - len(response_body))
                if not chunk:
                    raise socket.error("Connection closed by server")
                response_body += chunk
            response_buffer = response_header + response_body    
            response = response_buffer.decode().strip()
            print(f"{line}: {response}")

    except (socket.error, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        # TASK 4: Close the socket when done (already called for you — explain why
        # finally: is the right place to do this even if an error occurs above).
        sock.close()
        #The reason is the finally block guarantees execution no matter whether an error occurs in the preceding try block or not.

if __name__ == "__main__":
    main()
