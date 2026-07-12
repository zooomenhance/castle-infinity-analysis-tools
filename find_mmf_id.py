import struct

def find_mmf_id(mmf_path, target_id):
    with open(mmf_path, "rb") as f:
        count = struct.unpack("<I", f.read(4))[0]
        results = []
        for i in range(count):
            entry_data = f.read(12)
            offset, size, fid = struct.unpack("<III", entry_data)
            if fid == target_id:
                results.append({"index": i, "offset": offset, "size": size})
    return results

if __name__ == "__main__":
    mmf_path = r"C:\c8\beta\Art\art.mmf"
    res = find_mmf_id(mmf_path, 11)
    print(f"Found {len(res)} entries with ID 11:")
    for r in res:
        print(f"  Index {r['index']}, Offset {r['offset']:08X}, Size {r['size']}")
