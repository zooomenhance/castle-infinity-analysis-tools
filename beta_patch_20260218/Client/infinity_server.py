import socket
import threading
import time

PORTS = [1284, 1776]
HOST = '127.0.0.1'


def handle_client(conn, addr, port):
    """Handles the actual data exchange for a single connection."""
    try:
        with conn:
            data = conn.recv(1024)
            if not data:
                return

            print(f"\n[!!!] DATA ON PORT {port} from {addr}")
            print(f"[*] Raw: {data}")

            # --- PORT 1284: UPDATER ---
            # --- PORT 1284: UPDATER ---
            if port == 1284 and b'SEND' in data:
                print("[*] Sending Official Manifest + EOF...")
                # Adding a null terminator and extra newline to ensure the parser hits EOF
                manifest = b"[Version]\nSignature=Ultraviolet\nVersion=1.0.0\n\x00"
                header = len(manifest).to_bytes(4, byteorder='big')
                conn.sendall(header + manifest)
                # No sleep here, we want it to close immediately

            # --- PORT 1776: LOGIN ---
            elif port == 1776:
                print("[*] Login received. Firing 'Gate Open' Response...")

                # Header: 28 71 (Our ID)
                # Status: 00 01 (Success/Open)
                # Session: 00 00 00 01 (You are Player 1)
                payload = b'\x28\x71\x00\x01\x00\x00\x00\x01\x00\x00\x00\x00'

                # Length header: 4 bytes (header) + 12 bytes (payload) = 16
                header = (16).to_bytes(4, byteorder='big')

                conn.sendall(header + payload)
                print("[*] Gate Open sent. Watching for UI transition...")

            # Keep the connection alive for a split second so the game registers it
            time.sleep(0.1)
    except Exception as e:
        print(f"[-] Handler Error: {e}")


def listen_on_port(port):
    """Main listener loop for each port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, port))
        s.listen(5)  # Allow a small queue of connections
        print(f"[*] Trap set! Listening on port {port}...")

        while True:
            conn, addr = s.accept()
            # Start a new thread for EVERY individual connection attempt
            client_thread = threading.Thread(target=handle_client, args=(conn, addr, port))
            client_thread.start()


print("[*] Starting Castle Infinity Server Emulator...")
for port in PORTS:
    t = threading.Thread(target=listen_on_port, args=(port,))
    t.daemon = True
    t.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n[*] Shutting down.")