import os
import sys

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
    all_names = list_mmf_names(r"C:\c8\beta\Art\art.mmf")
    if len(sys.argv) > 1:
        idx = int(sys.argv[1])
        if 0 <= idx < len(all_names):
            print(f"{idx}: {all_names[idx]}")
        else:
            print("Index out of range.")
    else:
        print(f"Total names: {len(all_names)}")
