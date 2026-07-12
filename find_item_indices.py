import os

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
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

if __name__ == "__main__":
    import sys
    mmf_path = r"C:\c8\beta\Art\art.mmf"
    all_names = list_mmf_names(mmf_path)
    
    if len(sys.argv) > 1:
        targets = [t.upper() for t in sys.argv[1:]]
    else:
        targets = ["AIRBALL", "FLASHCUBE", "GORGONZOLA", "SALTFIGURE", "AIRFRESH"]
    
    for t in targets:
        for i, name in enumerate(all_names):
            if t in name.upper():
                print(f"Index {i}: {name}")
