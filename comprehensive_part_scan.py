import os
import re
import csv

# Configuration
sectors_dir = r"C:\c8\beta\Sys\Sectors"
connect_path = r"C:\c8\beta\Sys\connect.dat"
dump_root = r"C:\c8\C8 Dump\dump"
art_schtick = os.path.join(dump_root, "ART", "SCHTICK")

def get_sector_names():
    if not os.path.exists(connect_path): return {}
    with open(connect_path, "r") as f:
        lines = f.readlines()
    mapping = {}
    current_name = "Unknown Room"
    pattern = re.compile(r"^(\d+)\s+'\w+'\s+(\d+)\s+")
    for line in lines:
        line = line.strip()
        if "//" in line:
            current_comment = line.split("//")[-1].strip()
            if current_comment: current_name = current_comment
        match = pattern.search(line)
        if match:
            src = int(match.group(1))
            if src not in mapping or mapping[src] == "Unknown Room":
                mapping[src] = current_name
    return mapping

def get_part_definition(bp_id, part_id):
    folder_map = {"0": "HEADS", "1": "TORSOS", "2": "LEGS"}
    prefix_map = {"0": "H", "1": "T", "2": "L"}
    if bp_id not in folder_map: return f"Unknown Type ({bp_id})"
    
    dir_path = os.path.join(art_schtick, folder_map[bp_id])
    if not os.path.exists(dir_path): return "Art Folder Not Found"
    
    try: pid_str = f"{int(part_id):02d}"
    except: pid_str = str(part_id)
    search_prefix = f"{prefix_map[bp_id]}{pid_str}"
    
    for d in os.listdir(dir_path):
        if d.upper().startswith(search_prefix.upper()):
            return d
    return f"ID {part_id} (No name found)"

def comprehensive_scan():
    print("Starting comprehensive SCHTICK part scan...")
    sector_names = get_sector_names()
    
    # Regex for script-embedded variables (case insensitive)
    # Looking for both partID and bodyPart
    part_pattern = re.compile(rb"(?i)partID\s*=\s*(\d+)")
    body_pattern = re.compile(rb"(?i)bodyPart\s*=\s*(\d+)")
    
    all_parts = []
    
    for filename in os.listdir(sectors_dir):
        if filename.lower().endswith(".p") and "sector" in filename.lower():
            file_path = os.path.join(sectors_dir, filename)
            
            # Extract sector number from filename
            s_match = re.findall(r"\d+", filename)
            if not s_match: continue
            s_num = int("".join(s_match))
            room_name = sector_names.get(s_num, "Unknown")
            
            with open(file_path, "rb") as f:
                data = f.read()
                
                # Find every partID occurrence
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    
                    # Look in a window around the partID for the bodyPart definition
                    start_ctx = max(0, match.start() - 200)
                    end_ctx = min(len(data), match.end() + 200)
                    context = data[start_ctx:end_ctx]
                    
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "0" # Default to Head
                    
                    part_def = get_part_definition(bid, pid)
                    
                    all_parts.append({
                        "sector": s_num,
                        "room": room_name,
                        "part_id": pid,
                        "body_part": bid,
                        "definition": part_def
                    })

    # Sort and deduplicate
    all_parts.sort(key=lambda x: (x['sector'], int(x['part_id'])))
    
    output_path = r"c8_gemini_cli\comprehensive_parts_list.csv"
    with open(output_path, "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Sector", "Room Name", "Part ID", "Type ID", "Part Definition"])
        
        seen = set()
        for p in all_parts:
            key = (p['sector'], p['part_id'], p['body_part'])
            if key not in seen:
                writer.writerow([p['sector'], p['room'], p['part_id'], p['body_part'], p['definition']])
                seen.add(key)
                
    print(f"Scan complete. Found {len(seen)} unique part placements.")
    print(f"Results saved to: {output_path}")

if __name__ == "__main__":
    comprehensive_scan()
