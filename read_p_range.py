import sys

def read_range(file_path, start, count):
    print(f"Reading {file_path} from {start} for {count} bytes...")
    try:
        with open(file_path, "rb") as f:
            f.seek(start)
            data = f.read(count)
        
        # Print as hex and ascii
        hex_rows = []
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hex_str = " ".join(f"{b:02X}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
            hex_rows.append(f"{start+i:08X}: {hex_str:<48} |{ascii_str}|")
        
        for row in hex_rows:
            print(row)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        read_range(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    else:
        print("Usage: python read_p_range.py <file_path> <start> <count>")
