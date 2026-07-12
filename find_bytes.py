import sys

def find_bytes(file_path, hex_str):
    search_bytes = bytes.fromhex(hex_str)
    print(f"Searching for bytes {hex_str} in {file_path}...")
    with open(file_path, "rb") as f:
        data = f.read()
        pos = 0
        while True:
            pos = data.find(search_bytes, pos)
            if pos == -1: break
            print(f"Found at: {pos} (0x{pos:08X})")
            pos += len(search_bytes)

if __name__ == "__main__":
    if len(sys.argv) > 2:
        find_bytes(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python find_bytes.py <file_path> <hex_str>")
