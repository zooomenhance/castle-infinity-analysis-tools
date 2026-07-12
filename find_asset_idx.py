import struct
import os

def find_asset_id(mmf_path, target_name):
    with open(mmf_path, "rb") as f:
        f.seek(62440)
        names_data = f.read(200000) # Read enough for names
        
        # The names table structure is a bit complex with directory markers
        # Let's search for the bytes of the name
        target_bytes = target_name.encode('ascii')
        pos = names_data.find(target_bytes)
        if pos != -1:
            print(f"Found '{target_name}' at name table offset {pos}")
            # How to map this to an index?
            # Let's look at the bytes before it.
            # In my previous dump, names were null terminated or similar.
            # 0000FC4C: ... 31 2E 42 4D 50 00 ...
            # Let's count how many 00s (null terminators) are before it.
            count = names_data[:pos].count(b'\x00')
            print(f"Possible index (based on null count): {count}")
            return count
    return None

if __name__ == "__main__":
    idx = find_asset_id(r"C:\c8\beta\Art\art.mmf", "2.BMP")
