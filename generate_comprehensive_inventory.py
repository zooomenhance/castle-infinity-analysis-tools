import os
import re
import csv
import struct

# Paths
dump_root = r"C:\c8\C8 Dump\dump"
art_schtick = os.path.join(dump_root, "ART", "SCHTICK")
sectors_dir = r"C:\c8\beta\Sys\Sectors"
connect_path = r"C:\c8\beta\Sys\connect.dat"
globals_path = r"C:\c8\beta\Sys\Globals\globals.p"

# Item Asset Indices
ITEM_MAP = {
    2511: "Air Ball",
    2528: "Gorgonzola",
    2539: "Salt Figure",
    2473: "Flash Cube",
    2462: "Air Freshener",
    3402: "Air Freshener",
    354: "Grow Cap", # BACKGRN1 maybe? Let's check common ones
    355: "Grow Cap"  # BACKGRN2
}

BODY_PARTS = {"0": "Head", "1": "Torso", "2": "Legs"}

def get_sector_info():
    """Correctly map first column to Name and track exits."""
    if not os.path.exists(connect_path): return {}, {}
    with open(connect_path, "r") as f:
        lines = f.readlines()
    
    names = {}
    network = {}
    current_comment = "Unknown Room"
    
    # Pattern: ^[SectorNum] '[CODE]' [DestNum]
    pattern = re.compile(r"^(\d+)\s+'\w+'\s+(\d+)")
    
    for line in lines:
        line = line.strip()
        if not line: continue
        
        # Capture the comment for the upcoming sectors
        if "//" in line:
            current_comment = line.split("//")[-1].strip()
            continue
            
        match = pattern.search(line)
        if match:
            s_num = int(match.group(1))
            dest = int(match.group(2))
            
            # Map Name to current sector
            if s_num not in names or names[s_num] == "Unknown Room":
                names[s_num] = current_comment
            
            # Track Exits
            if s_num not in network: network[s_num] = set()
            if dest != s_num and dest != 0: # 0 is often a special code
                network[s_num].add(dest)
                
    return names, network

def get_part_definition(bp_id, part_id):
    folder_map = {"0": "HEADS", "1": "TORSOS", "2": "LEGS"}
    prefix_map = {"0": "H", "1": "T", "2": "L"}
    if bp_id not in folder_map: return f"Part {part_id}"
    dir_path = os.path.join(art_schtick, folder_map[bp_id])
    if not os.path.exists(dir_path): return f"Part {part_id}"
    try: pid_str = f"{int(part_id):02d}"
    except: pid_str = part_id
    search_prefix = f"{prefix_map[bp_id]}{pid_str}"
    for d in os.listdir(dir_path):
        if d.upper().startswith(search_prefix.upper()):
            return d[3:]
    return f"ID_{part_id}"

def dump_bmpv_mappings(file_path):
    if not os.path.exists(file_path): return {}
    with open(file_path, "rb") as f:
        data = f.read()
    pos, mappings = 0, {}
    while True:
        pos = data.find(b"VPMB", pos)
        if pos == -1: break
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            rid = struct.unpack("<I", data[start+16:start+20])[0]
            if start + 84 <= len(data):
                val = struct.unpack("<I", data[start+80:start+84])[0]
                mappings[rid] = val
        pos += 4
    return mappings

def generate_corrected_inventory():
    print("Building Corrected Castle Inventory...")
    sector_names, sector_network = get_sector_info()
    global_mappings = dump_bmpv_mappings(globals_path)
    
    final_rows = []
    
    part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
    body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")

    for s_num in range(1, 100):
        name = sector_names.get(s_num)
        if not name and s_num not in [1, 2, 21, 22, 28, 37]: continue # skip if not a main room
        if not name: name = f"Sector {s_num}"

        filename = f"sector{s_num:02d}.p"
        path = os.path.join(sectors_dir, filename)
        if not os.path.exists(path): path = os.path.join(sectors_dir, f"Sector{s_num:02d}.p")
        
        parts, items = [], []
        
        if os.path.exists(path):
            local_mappings = dump_bmpv_mappings(path)
            combined = {**global_mappings, **local_mappings}
            with open(path, "rb") as f:
                data = f.read()
                
                # Scan for Parts
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    ctx = data[max(0, match.start()-300):match.end()+300]
                    body_match = body_pattern.search(ctx)
                    bid = body_match.group(1).decode() if body_match else "0"
                    parts.append(f"{BODY_PARTS.get(bid, 'Head')}: {get_part_definition(bid, pid)}")
                
                # Scan for mapped Items
                for rid, asset_idx in combined.items():
                    if asset_idx in ITEM_MAP:
                        if struct.pack("<I", rid) in data:
                            items.append(ITEM_MAP[asset_idx])
                
                # Broad item name scan in binary
                if b"AIR BALL" in data.upper(): items.append("Air Ball")
                if b"FRESHNER" in data.upper() or b"FRESHENER" in data.upper(): items.append("Air Freshener")
                if b"GORGONZOLA" in data.upper(): items.append("Gorgonzola")
                if b"SALT FIGURE" in data.upper(): items.append("Salt Figure")

        exits = ", ".join(str(e) for e in sorted(list(sector_network.get(s_num, []))))
        final_rows.append([s_num, name, ", ".join(sorted(list(set(parts)))), ", ".join(sorted(list(set(items)))), exits])

    output_path = r"c8_gemini_cli\castle_comprehensive_inventory.csv"
    with open(output_path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Sector #", "Room Name", "SCHTICK Parts", "Items", "Exits To"])
        writer.writerows(final_rows)
            
    print(f"Corrected Inventory generated: {output_path}")

if __name__ == "__main__":
    generate_corrected_inventory()
