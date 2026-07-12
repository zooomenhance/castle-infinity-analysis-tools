import os
import re

connect_path = r"C:\c8\beta\Sys\connect.dat"

def parse_connect_dat():
    if not os.path.exists(connect_path):
        return "File not found."

    with open(connect_path, "r") as f:
        lines = f.readlines()

    mapping = {}
    current_name = "Unknown"
    
    # regex for transitions like: 01      'FOUN' 37 '3718'
    # Format: [TransitionID] [CODE] [SectorNum] [SubID] ...
    trans_pattern = re.compile(r"^\d+\s+'\w+'\s+(\d+)\s+")

    for line in lines:
        line = line.strip()
        if not line: continue
        
        # Check for comments
        if "//" in line:
            comment = line.split("//")[-1].strip()
            if comment:
                current_name = comment
        
        # Check for transition line
        match = trans_pattern.search(line)
        if match:
            s_num = int(match.group(1))
            if s_num not in mapping or mapping[s_num] == "Unknown":
                mapping[s_num] = current_name
                
    return mapping

if __name__ == "__main__":
    rooms = parse_connect_dat()
    print("Castle Infinity Sector Mapping:")
    print("-" * 40)
    for s_num in sorted(rooms.keys()):
        print(f"Sector {s_num:02d}: {rooms[s_num]}")
