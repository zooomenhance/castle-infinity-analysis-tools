import os

def list_mmf_names(mmf_path):
    with open(mmf_path, "rb") as f:
        # Index ends at 135244
        f.seek(62440)
        names_data = f.read(135244 - 62440)
        
        # Names are null separated and grouped by folder markers
        # The structure is something like:
        # [Folder Path]\0[FileName]\0[FileName]\0...
        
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
    for i in range(343, 361):
        if i < len(all_names):
            print(f"Index {i}: {all_names[i]}")
