import os
import sys

def find_string_in_file(file_path, search_str):
    print(f"Searching for '{search_str}' in {file_path}...")
    search_bytes = search_str.encode('ascii')
    with open(file_path, "rb") as f:
        data = f.read()
        
        # Try exact
        pos = data.find(search_bytes)
        if pos == -1:
            # Try lowercase
            pos = data.find(search_str.lower().encode('ascii'))
        if pos == -1:
            # Try uppercase
            pos = data.find(search_str.upper().encode('ascii'))
            
        if pos != -1:
            print(f"Found at offset: {pos} (0x{pos:08X})")
            start = max(0, pos - 128)
            end = min(len(data), pos + 512)
            context = data[start:end]
            # Print hex context too
            hex_part = " ".join(f"{b:02X}" for b in context[:64])
            print(f"Hex Context: {hex_part}")
            print(f"ASCII Context: {context.decode(errors='ignore')}")
        else:
            print("Not found.")

if __name__ == "__main__":
    if len(sys.argv) > 2:
        find_string_in_file(sys.argv[1], sys.argv[2])
    else:
        find_string_in_file(r"C:\c8\beta\Art\art.mmf", "SPLASH.BMP")
