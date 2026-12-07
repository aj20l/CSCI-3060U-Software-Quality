# manager class handling the file read and write 
class FileManager:
    def __init__(self, filePath, logger = None):
        self.filePath = filePath
        self.logger = logger

    # reads from a given file, entering each line into a list to be returned
    def read_file(self, file):
        entry = []
        try:
            with open(self.filePath + "/" + file, "r", encoding="utf-8") as f:
                while True:
                    line = f.readline().strip()
                    if line == "END" or line == "":
                        break
                    entry.append(line)
        except FileNotFoundError:
            if self.logger:
                self.logger.log_fatal_error("FileNotFoundError", "Required input file not found", file)
            raise
        except OSError as e:
            if self.logger:
                self.logger.log_fatal_error("IOError", f"Failed to read file ({e})", file)
            raise
        f.close()
        return entry

    # writes to a given file from a list of data
    def write_file(self, file, data_list):
        try:
            with open(self.filePath + "/" + file, "w", encoding="utf-8") as f:
                for data in data_list:
                    f.write(str(data) + "\n")
                f.write("END\n")
        except OSError as e:
            if self.logger:
                self.logger.log_fatal_error("IOError", f"Failed to write file ({e})", file)
            raise
