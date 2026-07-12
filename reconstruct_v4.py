import os
import struct
import sys
import base64

# Paths
mmf_path = r"C:\c8\beta\Art\art.mmf"
dump_root = r"C:\c8\C8 Dump\dump"
globals_path = r"C:\c8\beta\Sys\Globals\globals.p"

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
        count = struct.unpack("<I", f.read(4))[0]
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

def dump_bmpv_mappings(file_path):
    if not os.path.exists(file_path): return {}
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

def get_image_b64(file_path):
    if not os.path.exists(file_path):
        return None
    try:
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode('utf-8')
    except:
        return None

def reconstruct_sector_v4(sector_num):
    sector_path = fr"C:\c8\beta\Sys\Sectors\sector{sector_num:02d}.p"
    if not os.path.exists(sector_path):
        sector_path = fr"C:\c8\beta\Sys\Sectors\Sector{sector_num:02d}.p"
        
    print(f"Reconstructing Sector {sector_num} (Base64 Embedding)...")
    
    mmf_names = list_mmf_names(mmf_path)
    combined_mappings = dump_bmpv_mappings(globals_path)
    local_mappings = dump_bmpv_mappings(sector_path)
    combined_mappings.update(local_mappings)
    
    with open(sector_path, "rb") as f:
        data = f.read()
        
    tiles = []
    pos = 0
    # Use a cache for b64 strings to keep the HTML size smaller if images repeat
    img_cache = {}
    
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            tile_rid = struct.unpack("<I", data[start+16:start+20])[0]
            
            # Revised logic based on hex analysis:
            # - Coordinate X at +48, Y at +50
            # - BMPV RID at +80
            # - Secondary BMPV RID at +24
            
            x, y = struct.unpack("<hh", data[start+48:start+52])
            
            rid_80 = struct.unpack("<I", data[start+80:start+84])[0]
            rid_24 = struct.unpack("<I", data[start+24:start+28])[0]
            
            asset_index = None
            # Check mappings for both RIDs
            for rid in [rid_80, rid_24]:
                if rid in combined_mappings:
                    asset_index = combined_mappings[rid]
                    break
            
            if asset_index is not None and asset_index < len(mmf_names):
                rel_path = mmf_names[asset_index]
                full_path = os.path.join(dump_root, rel_path)
                
                if full_path not in img_cache:
                    img_cache[full_path] = get_image_b64(full_path)
                
                if img_cache[full_path]:
                    tiles.append({"x": x, "y": y, "img": img_cache[full_path], "name": rel_path})
        pos += 4

    if not tiles:
        print("No tiles found.")
        return

    min_x = min(t['x'] for t in tiles)
    max_x = max(t['x'] for t in tiles)
    min_y = min(t['y'] for t in tiles)
    max_y = max(t['y'] for t in tiles)
    
    room_name = f"Sector_{sector_num:02d}"
    output_html = f"c8_gemini_cli\\{room_name}_v4.html"
    
    html = f"""
    <html>
    <head>
        <title>Map: {room_name} (Embedded)</title>
        <style>
            body {{ background: #000; color: #fff; font-family: monospace; padding: 20px; }}
            .container {{ 
                position: relative; 
                width: 6000px; 
                height: 3000px; 
                background: #000;
                border: 2px solid #333;
            }}
            .tile {{ 
                position: absolute; 
                image-rendering: pixelated;
            }}
            .tile:hover {{ outline: 1px solid #0f0; z-index: 1000; }}
        </style>
    </head>
    <body>
        <h1>{room_name} Final Reconstruction</h1>
        <p>Tiles: {len(tiles)} (All images embedded)</p>
        <div class="container">
    """
    
    scale = 8
    for t in tiles:
        left = (t['x'] - min_x) // scale + 200
        top = (max_y - t['y']) // scale + 200
        html += f'<img class="tile" src="data:image/bmp;base64,{t["img"]}" style="left:{left}px; top:{top}px;" title="{t["name"]} ({t["x"]}, {t["y"]})">'
        
    html += "</div></body></html>"
    
    with open(output_html, "w") as out:
        out.write(html)
    print(f"Definitive map saved to {output_html}")

if __name__ == "__main__":
    s_num = 2
    if len(sys.argv) > 1:
        s_num = int(sys.argv[1])
    reconstruct_sector_v4(s_num)
