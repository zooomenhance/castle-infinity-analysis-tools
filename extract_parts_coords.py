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
            sector_num = re.findall(r"\d+", filename)
            if not sector_num: continue
            sector_num = sector_num[0]
            
            with open(file_path, "rb") as f:
                data = f.read()
                
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    
                    # Search window for context (look back and forward)
                    search_start = max(0, match.start() - 300)
                    search_end = min(len(data), match.end() + 300)
                    context = data[search_start:search_end]
                    
                    # Extract Body Part
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "unknown"
                    
                    # Extract Coordinates (looking for POINT{x, y})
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
    # Deduplicate and format output
    seen = set()
    for d in details:
        key = (d['sector'], d['partID'], d['bodyPart'])
        if key not in seen:
            print(f"Sector {d['sector']}: PartID {d['partID']} (BodyPart {d['bodyPart']})")
            if isinstance(d['coordinates'], list):
                # Usually the first or last point in the context block is the object's position
                print(f"  Coordinates found nearby: {', '.join([f'({p[0]}, {d[1]})' for p in d['coordinates']])}")
            else:
                print(f"  {d['coordinates']}")
            seen.add(key)
