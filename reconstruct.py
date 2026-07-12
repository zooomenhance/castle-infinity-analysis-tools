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

def extract_image_b64(mmf_f, entries, index):
    if index < 0 or index >= len(entries):
        return None
    e = entries[index]
    mmf_f.seek(e['offset'])
    data = mmf_f.read(e['size'])
    return base64.b64encode(data).decode('utf-8')

def reconstruct_room():
    entries = get_mmf_entries()
    
    with open(sector_path, "rb") as f:
        data = f.read()
    
    # 1. Background
    # We'll use the one we identified (Index 346)
    with open(mmf_path, "rb") as mmf_f:
        bg_b64 = extract_image_b64(mmf_f, entries, 346)
        
        # 2. Tiles
        tiles = []
        pos = 0
        while True:
            pos = data.find(b"VLIT", pos)
            if pos == -1: break
            
            start = pos - 8
            if data[start:start+4] == b"RSRC":
                # ID and AssetIndex
                asset_index = struct.unpack("<I", data[start+80:start+84])[0]
                x, y = struct.unpack("<hh", data[start+58:start+62])
                
                img_b64 = extract_image_b64(mmf_f, entries, asset_index)
                if img_b64:
                    tiles.append({"x": x, "y": y, "img": img_b64})
            pos += 4

    # 3. Generate HTML
    # Coordinate system seems to use large values. We'll normalize.
    if not tiles:
        print("No tiles found.")
        return

    min_x = min(t['x'] for t in tiles)
    max_x = max(t['x'] for t in tiles)
    min_y = min(t['y'] for t in tiles)
    max_y = max(t['y'] for t in tiles)
    
    html = f"""
    <html>
    <head>
        <title>Castle Infinity - Wading Pools Map</title>
        <style>
            body {{ background: #111; color: #eee; font-family: sans-serif; }}
            .canvas {{ 
                position: relative; 
                width: 2000px; 
                height: 1000px; 
                border: 2px solid #555;
                background: url(data:image/bmp;base64,{bg_b64});
                overflow: auto;
            }}
            .tile {{ position: absolute; image-rendering: pixelated; }}
        </style>
    </head>
    <body>
        <h1>Map: The Wading Pools (Sector 02)</h1>
        <div class="canvas">
    """
    
    for t in tiles:
        # Scale coordinates for display (e.g., / 16)
        # Offset to center
        left = (t['x'] - min_x) // 10 + 100
        top = (max_y - t['y']) // 10 + 100
        html += f'<img class="tile" src="data:image/bmp;base64,{t["img"]}" style="left:{left}px; top:{top}px;">\n'
        
    html += """
        </div>
    </body>
    </html>
    """
    
    with open("wading_pools_map.html", "w") as out:
        out.write(html)
    print("Map generated: wading_pools_map.html")

if __name__ == "__main__":
    reconstruct_room()
