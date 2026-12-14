import serial


class Controller:
    def __init__(self, port):
        self.connection = None
        if not port:
            return
        try:
            self.connection = serial.Serial(port, 115200, timeout=0)
            print(f"ESP32 baglandi: {port}")
        except (OSError, serial.SerialException) as error:
            print(f"ESP32 baglanamadi: {error}")

    def read_commands(self):
        if self.connection is None:
            return []

        commands = []
        try:
            for _ in range(8):
                if not self.connection.in_waiting:
                    break
                line = self.connection.readline().decode(
                    "ascii", errors="ignore"
                ).strip()
                if line in {"NEXT", "SELECT", "BACK"}:
                    commands.append(line)
        except (OSError, serial.SerialException) as error:
            print(f"ESP32 baglantisi kesildi: {error}")
            self.connection.close()
            self.connection = None
        return commands

    def close(self):
        if self.connection is not None:
            self.connection.close()