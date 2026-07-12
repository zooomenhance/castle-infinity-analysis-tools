import struct

def dump_first_tilv(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = data.find(b"VLIT")
    if pos != -1:
        start = pos - 8
        # Read 128 bytes to be safe
        block = data[start:start+128]
        print(f"Hex Dump of first TILV at {start:08X}:")
        for i in range(0, len(block), 16):
            chunk = block[i:i+16]
            hex_str = " ".join(f"{b:02X}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
            print(f"{start+i:08X}: {hex_str:<48} |{ascii_str}|")

if __name__ == "__main__":
    dump_first_tilv(r"C:\c8\beta\Sys\Sectors\sector02.p")
