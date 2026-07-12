import os
import struct
import sys

# Paths
mmf_path = r"C:\c8\beta\Art\art.mmf"
dump_root = r"C:\c8\C8 Dump\dump"
globals_path = r"C:\c8\beta\Sys\Globals\globals.p"

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
        count = struct.unpack("<I", f.read(4))[0]
        # We know names start at 62440 and index ends at 135244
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

def reconstruct_sector_v3(sector_num):
    sector_path = fr"C:\c8\beta\Sys\Sectors\sector{sector_num:02d}.p"
    if not os.path.exists(sector_path):
        sector_path = fr"C:\c8\beta\Sys\Sectors\Sector{sector_num:02d}.p"
        
    print(f"Reconstructing Sector {sector_num}...")
    
    mmf_names = list_mmf_names(mmf_path)
    
    # Combined Mappings: Globals + Local
    combined_mappings = dump_bmpv_mappings(globals_path)
    local_mappings = dump_bmpv_mappings(sector_path)
    combined_mappings.update(local_mappings)
    
    print(f"Loaded {len(combined_mappings)} asset mappings.")
    
    with open(sector_path, "rb") as f:
        data = f.read()
        
    tiles = []
    pos = 0
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            # The tile RID is at start+16, but we need the BMPV RID reference
            # In TILV, the reference to BMPV RID is usually at start+24 (confirmed in dump)
            bmpv_rid = struct.unpack("<I", data[start+24:start+28])[0]
            x, y = struct.unpack("<hh", data[start+58:start+62])
            
            asset_index = combined_mappings.get(bmpv_rid)
            if asset_index is not None and asset_index < len(mmf_names):
                rel_path = mmf_names[asset_index]
                full_path = os.path.join(dump_root, rel_path)
                tiles.append({"x": x, "y": y, "path": full_path, "rid": bmpv_rid})
            else:
                # Fallback: check if the value at +24 IS already an index?
                # (Some early rooms might do this)
                if bmpv_rid < 1000: # heuristic
                    rel_path = mmf_names[bmpv_rid]
                    full_path = os.path.join(dump_root, rel_path)
                    # tiles.append({"x": x, "y": y, "path": full_path, "rid": bmpv_rid})
                    pass
        pos += 4

    if not tiles:
        print("No tiles could be mapped. Try mapping directly from block RID.")
        return

    min_x = min(t['x'] for t in tiles)
    max_x = max(t['x'] for t in tiles)
    min_y = min(t['y'] for t in tiles)
    max_y = max(t['y'] for t in tiles)
    
    room_name = f"Sector_{sector_num:02d}"
    output_html = f"c8_gemini_cli\\{room_name}_v3.html"
    
    html = f"""
    <html>
    <head>
        <title>Map: {room_name} (V3)</title>
        <style>
            body {{ background: #1a1a1a; color: #fff; font-family: monospace; padding: 20px; }}
            .container {{ 
                position: relative; 
                width: 8000px; 
                height: 4000px; 
                background: #000;
                border: 2px solid #444;
            }}
            .tile {{ 
                position: absolute; 
                image-rendering: pixelated;
                outline: 1px solid rgba(255,255,255,0.05);
            }}
            .tile:hover {{ outline: 2px solid #0f0; z-index: 1000; background: rgba(0,255,0,0.2); }}
        </style>
    </head>
    <body>
        <h1>{room_name} Definitive Map</h1>
        <p>Mapped {len(tiles)} tiles using Global + Local Mappings.</p>
        <div class="container">
    """
    
    scale = 8 # Zoom level
    for t in tiles:
        img_src = t['path'].replace("\\", "/")
        left = (t['x'] - min_x) // scale + 400
        top = (max_y - t['y']) // scale + 400
        html += f'<img class="tile" src="file:///{img_src}" style="left:{left}px; top:{top}px;" title="RID: {t["rid"]} Coords: {t["x"]}, {t["y"]}">'
        
    html += "</div></body></html>"
    
    with open(output_html, "w") as out:
        out.write(html)
    print(f"Definitive map saved to {output_html}")

if __name__ == "__main__":
    s_num = 2
    if len(sys.argv) > 1:
        s_num = int(sys.argv[1])
    reconstruct_sector_v3(s_num)
