import os
import struct

def get_unique_assets(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = 0
    assets = set()
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            asset_id = struct.unpack("<I", data[start+24:start+28])[0]
            assets.add(asset_id)
        pos += 4
    return assets

if __name__ == "__main__":
    assets = get_unique_assets(r"C:\c8\beta\Sys\Sectors\sector02.p")
    print(f"Unique Asset IDs: {sorted(list(assets))}")
