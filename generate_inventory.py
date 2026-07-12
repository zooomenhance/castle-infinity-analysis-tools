import os
import re
import csv

# Configuration
dump_root = r"C:\c8\C8 Dump\dump"
art_schtick = os.path.join(dump_root, "ART", "SCHTICK")
sectors_dir = r"C:\c8\beta\Sys\Sectors"
connect_path = r"C:\c8\beta\Sys\connect.dat"

BODY_PARTS = {"0": "Head", "1": "Torso", "2": "Legs"}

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
            # Extract just the name after the prefix (e.g., "H01BALLOON" -> "BALLOON")
            return d[3:] if len(d) > 3 else d
    return f"{search_prefix}_Unknown"

def generate_inventory_csv():
    sector_names = get_sector_names()
    inventory = {}

    part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
    body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")
    
    # Other items/points
    points_pattern = re.compile(rb"points\s*=\s*(\d+)")
    goodies_pattern = re.compile(rb"GOODIES", re.IGNORECASE)
    dest_pattern = re.compile(rb"_destRoom\s*=\s*(\d+)")

    for filename in os.listdir(sectors_dir):
        if filename.lower().endswith(".p") and "sector" in filename.lower():
            s_match = re.findall(r"\d+", filename)
            if not s_match: continue
            s_num = int("".join(s_match))
            
            with open(os.path.join(sectors_dir, filename), "rb") as f:
                data = f.read()
                
                parts_found = []
                items_found = []
                
                # Scan for Parts
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    start = max(0, match.start() - 150)
                    context = data[start:match.end() + 150]
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "unknown"
                    
                    type_str = BODY_PARTS.get(bid, "?")
                    part_def = get_part_definition(bid, pid)
                    parts_found.append(f"{type_str}: {part_def}")

                # Scan for Points
                p_matches = points_pattern.findall(data)
                if p_matches:
                    total_pts = sum(int(p.decode()) for p in p_matches)
                    items_found.append(f"Score Points ({total_pts} total)")

                # Scan for Goodies
                if goodies_pattern.search(data):
                    items_found.append("Goodies/Treasure")
                
                # Scan for Exits
                dest_rooms = sorted(list(set(d.decode() for d in dest_pattern.findall(data))))
                if dest_rooms:
                    exits_str = "Exits to: " + ", ".join(dest_rooms)
                    items_found.append(exits_str)

                inventory[s_num] = {
                    "parts": ", ".join(sorted(list(set(parts_found)))),
                    "items": "; ".join(items_found)
                }

    # Write CSV
    output_path = r"c8_gemini_cli\castle_inventory.csv"
    with open(output_path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Sector Number", "Sector Name", "SCHTICK Parts", "Interactive Items & Features"])
        
        # Range of likely sectors
        for i in range(1, 100):
            if i in sector_names or i in inventory:
                name = sector_names.get(i, "Unknown Room")
                inv = inventory.get(i, {"parts": "", "items": ""})
                writer.writerow([i, name, inv['parts'], inv['items']])
                
    print(f"Inventory CSV generated: {output_path}")

if __name__ == "__main__":
    generate_inventory_csv()
