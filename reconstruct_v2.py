import os
import struct
import base64

mmf_path = r"C:\c8\beta\Art\art.mmf"
sector_path = r"C:\c8\beta\Sys\Sectors\sector02.p"

def get_mmf_entries():
    with open(mmf_path, "rb") as f:
        count = struct.unpack("<I", f.read(4))[0]
        entries = []
        for _ in range(count):
            offset, size, fid = struct.unpack("<III", f.read(12))
            entries.append({"offset": offset, "size": size})
    return entries

def dump_bmpv_mappings(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    pos = 0
    mappings = {}
    while True:
        pos = data.find(b"VPMB", pos)
        if pos == -1: break
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            local_id = struct.unpack("<I", data[start+16:start+20])[0]
            if start + 84 <= len(data):
                val = struct.unpack("<I", data[start+80:start+84])[0]
                mappings[local_id] = val
        pos += 4
    return mappings

def extract_image_b64(mmf_f, entries, index):
    # Some indices might be very large (bitmasks or flags)
    # Let's try to mask it to the bottom 16 bits or similar
    index = index & 0xFFFF
    if index < 0 or index >= len(entries):
        return None
    e = entries[index]
    mmf_f.seek(e['offset'])
    data = mmf_f.read(e['size'])
    # Verify it's a BMP
    if not data.startswith(b"BM"):
        return None
    return base64.b64encode(data).decode('utf-8')

def reconstruct_room_v2():
    entries = get_mmf_entries()
    mappings = dump_bmpv_mappings(sector_path)
    
    with open(sector_path, "rb") as f:
        data = f.read()
    
    with open(mmf_path, "rb") as mmf_f:
        # Background (Index 346 - 2.BMP)
        bg_b64 = extract_image_b64(mmf_f, entries, 346)
        
        tiles = []
        pos = 0
        while True:
            pos = data.find(b"VLIT", pos)
            if pos == -1: break
            
            start = pos - 8
            if data[start:start+4] == b"RSRC":
                # Local ID is at start+16
                local_id = struct.unpack("<I", data[start+16:start+20])[0]
                # Look up actual Asset Index
                asset_index = mappings.get(local_id)
                
                if asset_index is not None:
                    x, y = struct.unpack("<hh", data[start+58:start+62])
                    img_b64 = extract_image_b64(mmf_f, entries, asset_index)
                    if img_b64:
                        tiles.append({"x": x, "y": y, "img": img_b64})
                    else:
                        print(f"Warning: Asset {asset_index} for LocalID {local_id} is not a valid BMP.")
                else:
                    print(f"Warning: No mapping found for LocalID {local_id}")
            pos += 4

    if not tiles:
        print("No valid tiles found.")
        return

    min_x = min(t['x'] for t in tiles)
    max_x = max(t['x'] for t in tiles)
    min_y = min(t['y'] for t in tiles)
    max_y = max(t['y'] for t in tiles)
    
    print(f"Reconstructing map with {len(tiles)} tiles...")
    
    html = f"""
    <html>
    <head>
        <title>Castle Infinity - Wading Pools Map V2</title>
        <style>
            body {{ background: #222; color: #eee; font-family: sans-serif; }}
            .canvas {{ 
                position: relative; 
                width: 5000px; 
                height: 2000px; 
                border: 2px solid #555;
                background: #000;
                overflow: auto;
            }}
            .tile {{ position: absolute; image-rendering: pixelated; opacity: 0.8; }}
        </style>
    </head>
    <body>
        <h1>Map: The Wading Pools (V2)</h1>
        <div class="canvas">
    """
    
    for t in tiles:
        left = (t['x'] - min_x) // 8 + 200
        top = (max_y - t['y']) // 8 + 200
        html += f'<img class="tile" src="data:image/bmp;base64,{t["img"]}" style="left:{left}px; top:{top}px;">\n'
        
    html += """
        </div>
    </body>
    </html>
    """
    
    with open("c8_gemini_cli\\wading_pools_map_v2.html", "w") as out:
        out.write(html)
    print("Map generated: c8_gemini_cli\\wading_pools_map_v2.html")

if __name__ == "__main__":
    reconstruct_room_v2()
