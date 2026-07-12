import os
import re

sectors_dir = r"C:\c8\beta\Sys\Sectors"
part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")

def scan_sectors():
    results = []
    for filename in os.listdir(sectors_dir):
        if filename.endswith(".p") and "sector" in filename.lower():
            file_path = os.path.join(sectors_dir, filename)
            sector_num = re.findall(r"\d+", filename)
            if not sector_num:
                continue
            sector_num = sector_num[0]
            
            with open(file_path, "rb") as f:
                data = f.read()
                
                # Find all occurrences of partID
                parts = []
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    # Look back for bodyPart
                    start = max(0, match.start() - 100)
                    context = data[start:match.start()]
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "unknown"
                    parts.append({"partID": pid, "bodyPart": bid})
                
                if parts:
                    results.append({"sector": sector_num, "parts": parts})
    return results

if __name__ == "__main__":
    found_parts = scan_sectors()
    for res in found_parts:
        print(f"Sector {res['sector']}:")
        for p in res['parts']:
            print(f"  - PartID: {p['partID']}, BodyPart: {p['bodyPart']}")
