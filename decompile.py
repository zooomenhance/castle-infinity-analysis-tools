import struct
import os
import sys

class MMFDissector:
    def __init__(self, file_name):
        self.file_handle = open(file_name, 'rb')
    
    def read_zstr(self):
        s = bytes()
        c = self.file_handle.read(1)
        while c != b'\x00':
            s += c
            c = self.file_handle.read(1)

        return s.decode('ascii')

    def dump_assets(self):
        num_files, = struct.unpack('<I', self.file_handle.read(4))
        file_descriptors = []
        directory_descriptors = []

        for i in range(num_files):
            # From start of file: uint32_t num_files
            # File descriptor array: [uint32_t data_ptr, uint32_t reloff_file_name_ptr, uint32_t parent_directory_idx] * num_files
            # parent_directory_idx == 0xFFFF for end of file directory, with data_ptr pointing to EOF and reloff_file_name_ptr pointing to 0 (first file in file_name_directory)
            # Following file descriptor array: uint16_t num_directories
            # Directory descriptor array: [uint32_t reloff_dir_name_ptr] * num_directories
            # NOTE: Offset relative to filename directory, following below
            # Following directory descriptor array: uint32_t file_name_directory_size
            # Filename descriptor array: char file_name_directory[file_name_directory_size]
            # NOTE: All strings within file_name_directory are null-terminated.
            # Raw data follows.
            data_ptr, reloff_file_name_ptr, parent_directory_idx = struct.unpack('<III', self.file_handle.read(12))
            if parent_directory_idx == 0xFFFF:
                break

            # Peek next descriptor to get file data size (offset of next file's data pointer - offset of current file's data pointer)
            # A bit hacky, but it'll do...
            next_data_ptr, _, _ = struct.unpack('<III', self.file_handle.read(12))
            data_size = next_data_ptr - data_ptr
            self.file_handle.seek(-12, 1)

            file_descriptors.append((data_ptr, data_size, reloff_file_name_ptr, parent_directory_idx))

        num_directories, = struct.unpack('<H', self.file_handle.read(2))
        for i in range(num_directories):
            reloff_dir_name_ptr, = struct.unpack('<I', self.file_handle.read(4))
            directory_descriptors.append(reloff_dir_name_ptr)

        file_name_directory_size, = struct.unpack('<I', self.file_handle.read(4))
        file_name_directory_offset = self.file_handle.tell()
        data_directory_offset = file_name_directory_offset + file_name_directory_size

        directory_names = []
        for reloff_dir_name_ptr in directory_descriptors:
            self.file_handle.seek(file_name_directory_offset + reloff_dir_name_ptr)
            directory_names.append('/'.join(self.read_zstr().split('\\')))

        file_name_to_offset_and_size = {}
        for data_ptr, data_size, reloff_file_name_ptr, parent_directory_idx in file_descriptors:
            self.file_handle.seek(file_name_directory_offset + reloff_file_name_ptr)
            file_name_to_offset_and_size[os.path.join(directory_names[parent_directory_idx], self.read_zstr())] = (data_ptr, data_size)

        for file_name, (data_ptr, data_size) in file_name_to_offset_and_size.items():
            file_dir = os.path.dirname(file_name)
            file_name = os.path.basename(file_name)
            dump_dir_path = os.path.join('dump/', file_dir)
            dump_file_path = os.path.join(dump_dir_path, file_name)

            if not os.path.exists(dump_dir_path):
                os.makedirs(dump_dir_path)

            print(f'[+] Writing file {file_name} to {dump_file_path} on disk...')

            with open(dump_file_path, 'wb') as f:
                self.file_handle.seek(data_ptr)
                f.write(self.file_handle.read(data_size))

if __name__ == '__main__':
    c = MMFDissector(sys.argv[1])
    c.dump_assets()
