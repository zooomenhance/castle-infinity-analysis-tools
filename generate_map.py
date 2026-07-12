import os
import struct

def generate_grid_map(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    
    pos = 0
    coords = []
    
    # VLIT is the reversed EPYT tag for TILV
    while True:
        pos = data.find(b"VLIT", pos)
        if pos == -1: break
        
        start = pos - 8
        if data[start:start+4] == b"RSRC":
            # X and Y are at offset 58 and 60
            try:
                x, y = struct.unpack("<hh", data[start+58:start+62])
                coords.append((x, y))
            except:
                pass
        pos += 4
    
    if not coords:
        print("No coordinates found.")
        return

    # Find bounds
    min_x = min(c[0] for c in coords)
    max_x = max(c[0] for c in coords)
    min_y = min(c[1] for c in coords)
    max_y = max(c[1] for c in coords)
    
    print(f"Room Bounds: X({min_x} to {max_x}), Y({min_y} to {max_y})")
    
    # Scale to grid (e.g., 100x40 characters)
    grid_w = 100
    grid_h = 40
    
    range_x = max_x - min_x if max_x != min_x else 1
    range_y = max_y - min_y if max_y != min_y else 1
    
    grid = [[" " for _ in range(grid_w)] for _ in range(grid_h)]
    
    for x, y in coords:
        # Normalize to 0.0 - 1.0
        norm_x = (x - min_x) / range_x
        norm_y = (y - min_y) / range_y
        
        # Map to grid
        gx = int(norm_x * (grid_w - 1))
        gy = int(norm_y * (grid_h - 1))
        
        # Side scroller: usually Y increases upwards, but terminal prints downwards
        # So we flip Y
        gy = (grid_h - 1) - gy
        
        grid[gy][gx] = "#"

    # Print the map
    print("+" + "-" * grid_w + "+")
    for row in grid:
        print("|" + "".join(row) + "|")
    print("+" + "-" * grid_w + "+")

if __name__ == "__main__":
    generate_grid_map(r"C:\c8\beta\Sys\Sectors\sector02.p")
