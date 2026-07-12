import os
import struct

def extract_all_tiles_from_sector(sector_path, mmf_path, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    with open(sector_path, "rb") as f:
        data = f.read()
        
    with open(mmf_path, "rb") as f_mmf:
        # Get mmf count
        count = struct.unpack("<I", f_mmf.read(4))[0]
        entries = []
        for _ in range(count):
            offset, size, fid = struct.unpack("<III", f_mmf.read(12))
            entries.append({"offset": offset, "size": size})
            
        pos = 0
        tile_count = 0
        while True:
            pos = data.find(b"VLIT", pos)
            if pos == -1: break
            
            start = pos - 8
            if data[start:start+4] == b"RSRC":
                # Let's try every 4-byte value in the block as a potential index
                for offset in range(16, 96, 4):
                    val = struct.unpack("<I", data[start+offset:start+offset+4])[0]
                    # Mask and check if it's a valid mmf index
                    idx = val & 0xFFFF
                    if 0 < idx < len(entries):
                        e = entries[idx]
                        f_mmf.seek(e['offset'])
                        header = f_mmf.read(2)
                        if header == b"BM":
                            # Found a potential BMP!
                            f_mmf.seek(e['offset'])
                            img_data = f_mmf.read(e['size'])
                            out_name = f"tile_s2_{tile_count}_off{offset}_idx{idx}.bmp"
                            with open(os.path.join(output_dir, out_name), "wb") as out:
                                out.write(img_data)
                tile_count += 1
            pos += 4

if __name__ == "__main__":
    extract_all_tiles_from_sector(
        r"C:\c8\beta\Sys\Sectors\sector02.p",
        r"C:\c8\beta\Art\art.mmf",
        "c8_gemini_cli\\extracted_tiles_s2"
    )
