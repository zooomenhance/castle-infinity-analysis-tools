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

# Mapping setup
BODY_PARTS = {"0": "Head", "1": "Torso", "2": "Legs"}
ITEM_INDICES = {
    2511: "Air Ball",
    2528: "Gorgonzola",
    2539: "Salt Figure",
    2473: "Flash Cube",
    2462: "Air Freshener"
}

def get_sector_names():
    if not os.path.exists(connect_path): return {}
    with open(connect_path, "r") as f:
        lines = f.readlines()
    mapping = {}
    current_name = "Unknown"
    trans_pattern = re.compile(r"^\d+\s+'\w+'\s+(\d+)\s+")
    for line in lines:
        if "//" in line:
            comment = line.split("//")[-1].strip()
            if comment: current_name = comment
        match = trans_pattern.search(line)
        if match:
            s_num = int(match.group(1))
            if s_num not in mapping or mapping[s_num] == "Unknown":
                mapping[s_num] = current_name
    return mapping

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
            return d[3:] if len(d) > 3 else d
    return f"{search_prefix}_Unknown"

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

def generate_network_inventory():
    print("Generating Networked Inventory...")
    sector_names = get_sector_names()
    global_mappings = dump_bmpv_mappings(globals_path)
    
    inventory = {}
    connections = []

    part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
    body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")
    dest_pattern = re.compile(rb"_destRoom\s*=\s*(\d+)")

    for filename in os.listdir(sectors_dir):
        if filename.lower().endswith(".p") and "sector" in filename.lower():
            s_match = re.findall(r"\d+", filename)
            if not s_match: continue
            s_num = int("".join(s_match))
            
            sector_path = os.path.join(sectors_dir, filename)
            local_mappings = dump_bmpv_mappings(sector_path)
            combined_mappings = {**global_mappings, **local_mappings}
            
            with open(sector_path, "rb") as f:
                data = f.read()
                
                parts_found = []
                items_found = []
                exits_found = []

                # Scan for Parts (robust)
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    # Check wide context for bodyPart
                    start_ctx = max(0, match.start() - 250)
                    end_ctx = min(len(data), match.end() + 250)
                    context = data[start_ctx:end_ctx]
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "0" # Default to Head if unsure
                    
                    type_str = BODY_PARTS.get(bid, "Head")
                    part_def = get_part_definition(bid, pid)
                    parts_found.append(f"{type_str}: {part_def}")

                # Scan for Items using Mappings
                for rid, asset_idx in combined_mappings.items():
                    if asset_idx in ITEM_INDICES:
                        item_name = ITEM_INDICES[asset_idx]
                        # Verify this RID is actually used in the sector data
                        rid_bytes = struct.pack("<I", rid)
                        if rid_bytes in data:
                            items_found.append(item_name)
                
                # Scan for Connections
                for match in dest_pattern.finditer(data):
                    dest = int(match.group(1).decode())
                    if dest != s_num:
                        exits_found.append(dest)
                        connections.append([s_num, dest])

                inventory[s_num] = {
                    "parts": ", ".join(sorted(list(set(parts_found)))),
                    "items": ", ".join(sorted(list(set(items_found)))),
                    "exits": ", ".join(sorted(list(set(str(e) for e in exits_found))))
                }

    # Write CSV
    output_path = r"c8_gemini_cli\castle_network_inventory.csv"
    with open(output_path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Sector #", "Room Name", "SCHTICK Parts", "Items Discovered", "Exits To (Sectors)"])
        for i in range(1, 100):
            if i in sector_names or i in inventory:
                name = sector_names.get(i, "Unknown Room")
                inv = inventory.get(i, {"parts": "", "items": "", "exits": ""})
                writer.writerow([i, name, inv['parts'], inv['items'], inv['exits']])
                
    print(f"Detailed Inventory generated: {output_path}")

if __name__ == "__main__":
    generate_network_inventory()
