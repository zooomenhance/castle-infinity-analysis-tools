import os
import struct
import sys

# Paths
mmf_path = r"C:\c8\beta\Art\art.mmf"
dump_root = r"C:\c8\C8 Dump\dump"

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
        # Get count
        count = struct.unpack("<I", f.read(4))[0]
        # Skip index
        f.seek(4 + count * 12)
        # Names table size is roughly until the end of the file or next section
        # We know the names start at 62440 and index ends at 135244 from previous investigation
        # Let's just read the whole chunk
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
                # Store full relative path
                full_path = os.path.join(current_folder, name)
                names.append(full_path)
        return names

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

def reconstruct_sector(sector_num):
    sector_path = fr"C:\c8\beta\Sys\Sectors\sector{sector_num:02d}.p"
    if not os.path.exists(sector_path):
        sector_path = fr"C:\c8\beta\Sys\Sectors\Sector{sector_num:02d}.p"
        
    print(f"Reconstructing Sector {sector_num}...")
    
    mmf_names = list_mmf_names(mmf_path)
    mappings = dump_bmpv_mappings(sector_path)
    
    with open(sector_path, "rb") as f:
        data = f.read()
        
    tiles = []
    pos = 0
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            local_id = struct.unpack("<I", data[start+16:start+20])[0]
            x, y = struct.unpack("<hh", data[start+58:start+62])
            
            asset_index = mappings.get(local_id)
            if asset_index is not None and asset_index < len(mmf_names):
                rel_path = mmf_names[asset_index]
                # Convert to absolute dump path
                full_path = os.path.join(dump_root, rel_path)
                tiles.append({"x": x, "y": y, "path": full_path})
        pos += 4

    if not tiles:
        print("No tiles found.")
        return

    min_x = min(t['x'] for t in tiles)
    max_x = max(t['x'] for t in tiles)
    min_y = min(t['y'] for t in tiles)
    max_y = max(t['y'] for t in tiles)
    
    room_name = f"Sector_{sector_num:02d}"
    output_html = f"c8_gemini_cli\\{room_name}_map.html"
    
    html = f"""
    <html>
    <head>
        <title>Map: {room_name}</title>
        <style>
            body {{ background: #111; color: #eee; font-family: monospace; padding: 20px; }}
            .container {{ 
                position: relative; 
                width: 10000px; 
                height: 5000px; 
                background: #000;
                border: 5px solid #333;
                overflow: visible;
            }}
            .tile {{ 
                position: absolute; 
                image-rendering: pixelated;
                border: 1px solid rgba(255,255,255,0.1);
            }}
            .tile:hover {{ border: 1px solid red; z-index: 999; }}
        </style>
    </head>
    <body>
        <h1>{room_name} Reconstruction</h1>
        <p>Bounds: X({min_x} to {max_x}), Y({min_y} to {max_y}) | Tiles: {len(tiles)}</p>
        <div class="container">
    """
    
    # Scale coordinates. 10 seems like a good starting point for game units -> pixels
    scale = 8
    
    for t in tiles:
        # Convert path for HTML
        img_src = t['path'].replace("\\", "/")
        left = (t['x'] - min_x) // scale + 500
        top = (max_y - t['y']) // scale + 500
        html += f'<img class="tile" src="file:///{img_src}" style="left:{left}px; top:{top}px;" title="Coords: {t["x"]}, {t["y"]} Path: {t["path"]}">'
        
    html += """
        </div>
    </body>
    </html>
    """
    
    with open(output_html, "w") as out:
        out.write(html)
    print(f"Map saved to {output_html}")

if __name__ == "__main__":
    s_num = 2
    if len(sys.argv) > 1:
        s_num = int(sys.argv[1])
    reconstruct_sector(s_num)
