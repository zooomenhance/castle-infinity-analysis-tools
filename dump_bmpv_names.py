import os
import struct

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
        f.seek(62440)
        names_data = f.read(135244 - 62440)
        names = []
        current_folder = ""
        parts = names_data.split(b"\x00")
        for p in parts:
            name = p.decode(errors='ignore')
            if "\\" in name:
                current_folder = name
            elif name:
                full_path = os.path.join(current_folder, name)
                names.append(full_path)
        return names

def dump_bmpv_names(sector_path, mmf_path):
    names = list_mmf_names(mmf_path)
    with open(sector_path, "rb") as f:
        data = f.read()
    
    pos = 0
    while True:
        pos = data.find(b"VPMB", pos)
        if pos == -1: break
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            local_id = struct.unpack("<I", data[start+16:start+20])[0]
            val = struct.unpack("<I", data[start+80:start+84])[0]
            # Val is index into mmf index.
            # Let's map it to the name.
            if 0 <= val < len(names):
                print(f"BMPV ID {local_id} -> Index {val}: {names[val]}")
            else:
                print(f"BMPV ID {local_id} -> Index {val} (OUT OF RANGE)")
        pos += 4

if __name__ == "__main__":
    dump_bmpv_names(r"C:\c8\beta\Sys\Sectors\sector02.p", r"C:\c8\beta\Art\art.mmf")
