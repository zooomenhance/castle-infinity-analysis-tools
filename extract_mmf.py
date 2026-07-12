import struct
import os

def extract_mmf(mmf_path):
    with open(mmf_path, "rb") as f:
        # Header: File count and offset to something (maybe end of index)
        count_bytes = f.read(4)
        file_count = struct.unpack("<I", count_bytes)[0]
        print(f"File Count: {file_count}")
        
        # Read index
        # Based on dump, entries are 12 bytes?
        # Offset (4), Size (4), ID (4)
        entries = []
        for i in range(file_count):
            entry_data = f.read(12)
            if len(entry_data) < 12: break
            offset, size, fid = struct.unpack("<III", entry_data)
            entries.append({"offset": offset, "size": size, "id": fid})
            
        # The strings start after the index?
        # My previous search found SPLASH.BMP at 63927
        # 5203 entries * 12 bytes = 62436
        # 62436 + 4 = 62440
        # Let's read the names
        f.seek(62440)
        # Names table seems to have a count too?
        # Or just a sequence of null-terminated strings or length-prefixed?
        # Actually, looking at the dump, it seems to be strings with directory markers.
        
        # Let's just find "2.BMP" in the name table and get its index
        # Actually, let's look at the "2.BMP" context again.
        # 0000FC4C: 53 5C 00 31 2E 42 4D 50 00 31 30 2E 42 4D 50 00  |S\.1.BMP.10.BMP.|
        # 0000FC5C: 31 31 2E 42 4D 50 00 32 2E 42 4D 50 00 33 2E 42  |11.BMP.2.BMP.3.B|
        
        # There are 104 tiles in Sector 02.
        # Backgrounds are usually large.
        # Let's sort entries by size and look for the biggest one that could be a BMP.
        
        sorted_entries = sorted(entries, key=lambda x: x['size'], reverse=True)
        print("Top 10 largest files:")
        for e in sorted_entries[:10]:
            print(f"  ID: {e['id']}, Offset: {e['offset']:08X}, Size: {e['size']}")
            
        # Let's extract the largest one (likely the splash or a main background)
        largest = sorted_entries[0]
        f.seek(largest['offset'])
        img_data = f.read(largest['size'])
        with open("largest_asset.bmp", "wb") as out:
            out.write(img_data)
        print(f"Extracted largest asset to largest_asset.bmp (ID {largest['id']})")

        # Extract index 346
        if len(entries) > 346:
             e = entries[346]
             print(f"Asset 346 (Confirmed 2.BMP): Offset {e['offset']:08X}, Size {e['size']}")
             f.seek(e['offset'])
             with open("wading_pools_bg.bmp", "wb") as out:
                 out.write(f.read(e['size']))

if __name__ == "__main__":
    extract_mmf(r"C:\c8\beta\Art\art.mmf")
