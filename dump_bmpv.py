import os
import struct

def dump_bmpv_mappings(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = 0
    mappings = {}
    # BMPV reversed is VPMB
    while True:
        pos = data.find(b"VPMB", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            local_id = struct.unpack("<I", data[start+16:start+20])[0]
            # Offset 80 seems to have the index?
            # In 00000058: B4 68 02 00 -> 0x000268B4
            # Let's try offset 80
            if start + 84 <= len(data):
                val = struct.unpack("<I", data[start+80:start+84])[0]
                mappings[local_id] = val
        pos += 4
    return mappings

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = r"C:\c8\beta\Sys\Sectors\sector02.p"
    maps = dump_bmpv_mappings(target)
    for lid in sorted(maps.keys()):
        print(f"Local ID {lid} -> Value {maps[lid]}")
