import os
import struct

def dump_tiles(file_path):
    print(f"Dumping tiles from {file_path}...")
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = 0
    tiles = []
    # Search for "TILV" anywhere
    while True:
        pos = data.find(b"TILV", pos)
        if pos == -1: break
        
        # In Sector02.p, I saw TILV at 0x5F01 (24321)
        # Looking at my previous hex dump:
        # 5F01: 52 53 52 43 45 50 59 54 56 4C 49 54 54 4E 44 49
        # 5F01 is "RSRC"
        # 5F05 is "EPYT"
        # 5F09 is "VLIT" (TILV reversed)
        # 5F0D is "TNDI"
        
        # Let's search for "VLIT" instead
        pos += 4
        
    pos = 0
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        # Found VLIT (TILV)
        # The TNDI (ID) follows at offset +4
        start = pos - 8 # Should be RSRC
        
        if data[start:start+4] == b"RSRC":
            # Extract Tile ID (little endian) at start+16
            tile_id = struct.unpack("<I", data[start+16:start+20])[0]
            
            # Coordinates at start+42?
            # From previous dump: AC 03 73 01 is at start + 58
            # Let's look at offset 58
            x, y = struct.unpack("<hh", data[start+58:start+62])
            
            # Asset ID at start+24?
            asset_id = struct.unpack("<I", data[start+24:start+28])[0]
            
            tiles.append({"id": tile_id, "x": x, "y": y, "asset_id": asset_id, "offset": start})
            
        pos += 4
    
    return tiles

if __name__ == "__main__":
    tiles = dump_tiles(r"C:\c8\beta\Sys\Sectors\sector02.p")
    print(f"Found {len(tiles)} tiles.")
    for t in tiles[:20]: # Show first 20
        print(f"Tile at {t['offset']:08X}: ID={t['id']}, X={t['x']}, Y={t['y']}, AssetID=0x{t['asset_id']:08X}")
