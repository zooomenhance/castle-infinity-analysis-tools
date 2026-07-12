import struct

def get_bmp_dims(file_path):
    with open(file_path, "rb") as f:
        f.seek(18)
        width, height = struct.unpack("<II", f.read(8))
        print(f"File: {file_path}, Width: {width}, Height: {height}")

if __name__ == "__main__":
    get_bmp_dims("tile_670.bmp")
    get_bmp_dims("wading_pools_bg.bmp")
