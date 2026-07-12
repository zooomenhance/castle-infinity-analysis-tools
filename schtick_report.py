import os
import re
import base64
import csv

dump_root = r"C:\c8\C8 Dump\dump"
art_schtick = os.path.join(dump_root, "ART", "SCHTICK")
sectors_dir = r"C:\c8\beta\Sys\Sectors"
connect_path = r"C:\c8\beta\Sys\connect.dat"

# Map bodyPart ID to folder and prefix
BODY_PARTS = {
    "0": ("HEADS", "H"),
    "1": ("TORSOS", "T"),
    "2": ("LEGS", "L")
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

def get_part_name(bp_id, part_id):
    if bp_id not in BODY_PARTS:
        return f"UnknownBP_{bp_id}_Part_{part_id}"
    folder, prefix = BODY_PARTS[bp_id]
    dir_path = os.path.join(art_schtick, folder)
    if not os.path.exists(dir_path):
        return f"DirNotFound_{folder}_Part_{part_id}"
    try:
        pid_str = f"{int(part_id):02d}"
    except:
        pid_str = part_id
    search_prefix = f"{prefix}{pid_str}"
    for d in os.listdir(dir_path):
        if d.upper().startswith(search_prefix.upper()):
            return d
    return f"{search_prefix}_Unknown"

def get_part_image(bp_id, part_name):
    if bp_id not in BODY_PARTS: return None
    folder, _ = BODY_PARTS[bp_id]
    part_dir = os.path.join(art_schtick, folder, part_name)
    if not os.path.exists(part_dir): return None
    files = os.listdir(part_dir)
    target_file = next((f for f in files if f.lower().endswith("s01.png")), None)
    if not target_file:
        target_file = next((f for f in files if f.lower().endswith(".png")), None)
    if target_file:
        try:
            with open(os.path.join(part_dir, target_file), "rb") as img_f:
                return base64.b64encode(img_f.read()).decode('utf-8')
        except:
            return None
    return None

def scan_for_parts():
    part_pattern = re.compile(rb"partID\s*=\s*(\d+)")
    body_pattern = re.compile(rb"bodyPart\s*=\s*(\d+)")
    results = {}
    for filename in os.listdir(sectors_dir):
        if filename.lower().endswith(".p") and "sector" in filename.lower():
            sector_num_match = re.findall(r"\d+", filename)
            if not sector_num_match: continue
            sector_num = "".join(sector_num_match)
            with open(os.path.join(sectors_dir, filename), "rb") as f:
                data = f.read()
                for match in part_pattern.finditer(data):
                    pid = match.group(1).decode()
                    start = max(0, match.start() - 150)
                    context = data[start:match.end() + 150]
                    body_match = body_pattern.search(context)
                    bid = body_match.group(1).decode() if body_match else "unknown"
                    if sector_num not in results: results[sector_num] = []
                    name = get_part_name(bid, pid)
                    img = get_part_image(bid, name)
                    results[sector_num].append({
                        "partID": pid, "bodyPart": bid, "name": name, "image": img
                    })
    return results

def generate_reports():
    print("Generating reports with room names and CSV export...")
    data = scan_for_parts()
    sector_names = get_sector_names()
    
    # HTML Report
    html = """<html><head><title>SCHTICK Parts Report</title><style>
        body { background: #121212; color: #e0e0e0; font-family: sans-serif; padding: 40px; }
        h1 { color: #00ffcc; border-bottom: 2px solid #333; }
        .sector-card { background: #1e1e1e; border-radius: 8px; padding: 20px; margin-bottom: 30px; border-left: 5px solid #00ffcc; }
        .sector-title { font-size: 24px; font-weight: bold; color: #fff; }
        .room-name { font-size: 18px; color: #00ffcc; margin-bottom: 15px; font-style: italic; }
        .parts-list { display: flex; flex-wrap: wrap; gap: 20px; }
        .part-item { background: #2d2d2d; padding: 15px; border-radius: 6px; width: 220px; text-align: center; }
        .part-img { width: 100px; height: 100px; object-fit: contain; background: #000; margin-bottom: 10px; border: 1px solid #444; }
    </style></head><body><h1>SCHTICK Parts Manifest</h1>"""
    
    csv_data = [["Sector Number", "Room Name", "Part Type", "Part ID", "Definition"]]
    
    for s_num in sorted(data.keys(), key=lambda x: int(x)):
        name_of_room = sector_names.get(int(s_num), "Unknown Room")
        html += f'<div class="sector-card"><div class="sector-title">Sector {s_num}</div><div class="room-name">{name_of_room}</div><div class="parts-list">'
        seen = set()
        for p in sorted(data[s_num], key=lambda x: x['bodyPart']):
            key = f"{p['bodyPart']}_{p['partID']}"
            if key in seen: continue
            seen.add(key)
            type_name = BODY_PARTS.get(p['bodyPart'], ('Unknown','?'))[0]
            csv_data.append([s_num, name_of_room, type_name, p['partID'], p['name']])
            img_tag = f'<img class="part-img" src="data:image/png;base64,{p["image"]}">' if p['image'] else '<div class="part-img">No Image</div>'
            html += f'<div class="part-item">{img_tag}<div style="font-weight:bold;color:#00ffcc">{p["name"]}</div><div>ID: {p["partID"]} | {type_name}</div></div>'
        html += '</div></div>'
    
    html += "</body></html>"
    with open(r"c8_gemini_cli\schtick_parts_report.html", "w") as out: out.write(html)
    with open(r"c8_gemini_cli\schtick_parts_manifest.csv", "w", newline='') as out:
        writer = csv.writer(out)
        writer.writerows(csv_data)
    print(f"HTML Report: c8_gemini_cli\schtick_parts_report.html")
    print(f"CSV for Google Sheets: c8_gemini_cli\schtick_parts_manifest.csv")

if __name__ == "__main__":
    generate_reports()
