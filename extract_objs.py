import os
import re
import struct

def extract_room_objects(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    # EFCT reversed is TCFE
    pos = 0
    objects = []
    while True:
        pos = data.find(b"TCFE", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            # Extract Local ID
            local_id = struct.unpack("<I", data[start+16:start+20])[0]
            
            # Script block usually follows. Let's look for "artID ="
            search_end = min(len(data), start + 1000)
            context = data[start:search_end]
            
            id_match = re.search(rb"(?:artID|partID|tileID|assetID)\s*=\s*(\d+)", context)
            art_id = id_match.group(1).decode() if id_match else "unknown"
            
            # Look for coordinates
            point_match = re.search(rb"POINT\{\s*(-?\d+)\s*,\s*(-?\d+)\s*\}", context)
            if point_match:
                x, y = point_match.groups()
                coords = (int(x), int(y))
            else:
                # Some objects might have coordinates in binary
                coords = "No explicit point"
            
            objects.append({"id": local_id, "art_id": art_id, "coords": coords})
            
        pos += 4
    return objects

if __name__ == "__main__":
    objs = extract_room_objects(r"C:\c8\beta\Sys\Sectors\sector02.p")
    for o in objs:
        print(f"Object {o['id']}: ArtID={o['art_id']}, Coords={o['coords']}")
