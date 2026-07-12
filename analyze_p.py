import os
import sys
import struct

def analyze_p_file(file_path):
    print(f"Analyzing {file_path}...")
    with open(file_path, "rb") as f:
        data = f.read()
        
    pos = 0
    tags = []
    while True:
        pos = data.find(b"RSRC", pos)
        if pos == -1: break
        
        if data[pos+4:pos+8] == b"EPYT":
            rtype = data[pos+8:pos+12][::-1].decode(errors='ignore')
            if data[pos+12:pos+16] == b"TNDI":
                rid = struct.unpack("<I", data[pos+16:pos+20])[0]
                tags.append((rtype, rid, pos))
        pos += 4
        
    for rtype, rid, p in tags:
        print(f"  Type: {rtype}, ID: {rid}, Offset: {p}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze_p_file(sys.argv[1])
    else:
        analyze_p_file(r"C:\c8\beta\Sys\Sectors\sector02.p")
