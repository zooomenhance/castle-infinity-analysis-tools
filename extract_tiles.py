import struct
import os

def extract_specific_indices(mmf_path, indices):
    with open(mmf_path, "rb") as f:
        f.read(4) # skip count
        entries = []
        for i in range(max(indices) + 1):
            entry_data = f.read(12)
            if len(entry_data) < 12: break
            if i in indices:
                offset, size, fid = struct.unpack("<III", entry_data)
                entries.append({"index": i, "offset": offset, "size": size})
            
        for e in entries:
            f.seek(e['offset'])
            data = f.read(e['size'])
            filename = f"tile_{e['index']}.bmp"
            with open(filename, "wb") as out:
                out.write(data)
            print(f"Extracted index {e['index']} to {filename}")

if __name__ == "__main__":
    extract_specific_indices(r"C:\c8\beta\Art\art.mmf", [670, 683, 685, 741])
