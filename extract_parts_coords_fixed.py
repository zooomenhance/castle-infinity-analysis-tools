import os
import re

sectors_dir = r"C:\c8\beta\Sys\Sectors"
part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")
point_pattern = re.compile(rb"POINT\{\s*(-?\d+)\s*,\s*(-?\d+)\s*\}")

def scan_sectors_detailed():
    results = []
    for filename in os.listdir(sectors_dir):
        if filename.endswith(".p") and "sector" in filename.lower():
            file_path = os.path.join(sectors_dir, filename)
            sector_num_match = re.findall(r"\d+", filename)
            if not sector_num_match: continue
            sector_num = sector_num_match[0]
            
            with open(file_path, "rb") as f:
                data = f.read()
                
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    
                    search_start = max(0, match.start() - 500)
                    search_end = min(len(data), match.end() + 500)
                    context = data[search_start:search_end]
                    
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "unknown"
                    
                    points = []
                    for p_match in point_pattern.finditer(context):
                        x, y = p_match.groups()
                        points.append((x.decode(), y.decode()))
                    
                    results.append({
                        "sector": sector_num,
                        "partID": pid,
                        "bodyPart": bid,
                        "coordinates": points if points else "No explicit POINT found"
                    })
    return results

if __name__ == "__main__":
    details = scan_sectors_detailed()
    seen = set()
    for d in details:
        key = (d['sector'], d['partID'], d['bodyPart'])
        if key not in seen:
            print(f"Sector {d['sector']}: PartID {d['partID']} (BodyPart {d['bodyPart']})")
            if isinstance(d['coordinates'], list):
                # Print all points found in the surrounding script block
                coord_str = ", ".join([f"({p[0]}, {p[1]})" for p in d['coordinates']])
                print(f"  Possible Coordinates: {coord_str}")
            else:
                print(f"  {d['coordinates']}")
            seen.add(key)
