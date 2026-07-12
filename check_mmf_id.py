import struct

def get_entry_id(mmf_path, index):
    with open(mmf_path, "rb") as f:
        f.seek(4 + index * 12 + 8) # skip count, offset, size
        fid = struct.unpack("<I", f.read(4))[0]
    return fid

if __name__ == "__main__":
    mmf_path = r"C:\c8\beta\Art\art.mmf"
    fid = get_entry_id(mmf_path, 680)
    print(f"Asset Index 680 has ID: {fid} (0x{fid:08X})")
    
    # Let's check index 346 (2.BMP)
    fid2 = get_entry_id(mmf_path, 346)
    print(f"Asset Index 346 has ID: {fid2} (0x{fid2:08X})")
