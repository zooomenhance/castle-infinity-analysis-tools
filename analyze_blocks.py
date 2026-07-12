import os
import struct

def dump_rsrc_blocks(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = 0
    blocks = []
    while True:
        pos = data.find(b"RSRC", pos)
        if pos == -1: break
        
        # Find next RSRC
        next_pos = data.find(b"RSRC", pos + 4)
        if next_pos == -1: next_pos = len(data)
        
        block_data = data[pos:next_pos]
        rtype = block_data[8:12][::-1].decode(errors='ignore')
        rid = struct.unpack("<I", block_data[16:20])[0]
        
        blocks.append({"type": rtype, "id": rid, "data": block_data})
        pos = next_pos
    
    return blocks

if __name__ == "__main__":
    blocks = dump_rsrc_blocks(r"C:\c8\beta\Sys\Sectors\sector02.p")
    for b in blocks:
        if b['type'] == "BMPV" and b['id'] == 56:
            print(f"BMPV ID {b['id']} found!")
            hex_str = " ".join(f"{x:02X}" for x in b['data'])
            print(f"  {hex_str}")
