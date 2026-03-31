import ctypes
from ctypes import wintypes

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = -1

kernel32 = ctypes.windll.kernel32

class DCB(ctypes.Structure):
    _fields_ = [
        ("DCBlength", wintypes.DWORD),
        ("BaudRate", wintypes.DWORD),
        ("wPeriod", wintypes.WORD),
        ("wPeriod2", wintypes.WORD),
        ("wReserved1", wintypes.WORD),
        ("XonLim", wintypes.WORD),
        ("XoffLim", wintypes.WORD),
        ("ByteSize", wintypes.BYTE),
        ("Parity", wintypes.BYTE),
        ("StopBits", wintypes.BYTE),
        ("XonChar", ctypes.c_char),
        ("XoffChar", ctypes.c_char),
        ("ErrorChar", ctypes.c_char),
        ("EofChar", ctypes.c_char),
        ("EvtChar", ctypes.c_char),
        ("wReserved2", wintypes.WORD)
    ]


class COMMTIMEOUTS(ctypes.Structure):
    _fields_ = [
        ("ReadIntervalTimeout", wintypes.DWORD),
        ("ReadTotalTimeoutMultiplier", wintypes.DWORD),
        ("ReadTotalTimeoutConstant", wintypes.DWORD),
        ("WriteTotalTimeoutMultiplier", wintypes.DWORD),
        ("WriteTotalTimeoutConstant", wintypes.DWORD)
    ]


SetupComm = kernel32.SetupComm
SetupComm.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD]
SetupComm.restype = wintypes.BOOL

GetCommState = kernel32.GetCommState
GetCommState.argtypes = [wintypes.HANDLE, ctypes.POINTER(DCB)]
GetCommState.restype = wintypes.BOOL

SetCommState = kernel32.SetCommState
SetCommState.argtypes = [wintypes.HANDLE, ctypes.POINTER(DCB)]
SetCommState.restype = wintypes.BOOL

SetCommTimeouts = kernel32.SetCommTimeouts
SetCommTimeouts.argtypes = [wintypes.HANDLE, ctypes.POINTER(COMMTIMEOUTS)]
SetCommTimeouts.restype = wintypes.BOOL

CreateFileW = kernel32.CreateFileW
CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
CreateFileW.restype = wintypes.HANDLE

CloseHandle = kernel32.CloseHandle
CloseHandle.argtypes = [wintypes.HANDLE]
CloseHandle.restype = wintypes.BOOL

WriteFile = kernel32.WriteFile
WriteFile.argtypes = [wintypes.HANDLE, wintypes.LPCVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
WriteFile.restype = wintypes.BOOL

ReadFile = kernel32.ReadFile
ReadFile.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID]
ReadFile.restype = wintypes.BOOL

FlushFileBuffers = kernel32.FlushFileBuffers
FlushFileBuffers.argtypes = [wintypes.HANDLE]
FlushFileBuffers.restype = wintypes.BOOL


class SerialPort:
    def __init__(self, port, baud_rate=9600, byte_size=8, parity='N', stop_bits=1, timeout=1):
        self.port = f"\\\\.\\{port}" if len(port) > 4 else port
        self.baud_rate = baud_rate
        self.byte_size = byte_size
        self.parity = parity
        self.stop_bits = stop_bits
        self.timeout = timeout
        self.handle = None
        self._connected = False

    def open(self):
        self.handle = CreateFileW(
            self.port,
            GENERIC_READ | GENERIC_WRITE,
            0,
            None,
            OPEN_EXISTING,
            0,
            None
        )
        
        if self.handle == INVALID_HANDLE_VALUE or self.handle < 0:
            self.handle = None
            return False

        SetupComm(self.handle, 4096, 4096)
        
        dcb = DCB()
        dcb.DCBlength = ctypes.sizeof(DCB)
        dcb.BaudRate = self.baud_rate
        dcb.ByteSize = self.byte_size
        
        parity_map = {'N': 0, 'O': 1, 'E': 2, 'M': 3, 'S': 4}
        dcb.Parity = parity_map.get(self.parity.upper(), 0)
        
        stop_bits_map = {1: 0, 1.5: 1, 2: 2}
        dcb.StopBits = stop_bits_map.get(self.stop_bits, 0)
        
        if not SetCommState(self.handle, ctypes.byref(dcb)):
            self.close()
            return False

        timeouts = COMMTIMEOUTS()
        timeouts.ReadIntervalTimeout = 0
        timeouts.ReadTotalTimeoutConstant = int(self.timeout * 1000)
        timeouts.ReadTotalTimeoutMultiplier = 0
        timeouts.WriteTotalTimeoutConstant = int(self.timeout * 1000)
        timeouts.WriteTotalTimeoutMultiplier = 0
        
        if not SetCommTimeouts(self.handle, ctypes.byref(timeouts)):
            self.close()
            return False

        self._connected = True
        return True

    def close(self):
        if self.handle and self.handle != INVALID_HANDLE_VALUE:
            CloseHandle(self.handle)
        self.handle = None
        self._connected = False

    def is_open(self):
        return self._connected and self.handle is not None

    def write(self, data):
        if not self.is_open():
            return 0
        
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        buffer = ctypes.create_string_buffer(data)
        bytes_written = wintypes.DWORD()
        
        result = WriteFile(
            self.handle,
            buffer,
            len(data),
            ctypes.byref(bytes_written),
            None
        )
        
        if result:
            return bytes_written.value
        return 0

    def read(self, size=1):
        if not self.is_open():
            return b''
        
        buffer = ctypes.create_string_buffer(size)
        bytes_read = wintypes.DWORD()
        
        result = ReadFile(
            self.handle,
            buffer,
            size,
            ctypes.byref(bytes_read),
            None
        )
        
        if result and bytes_read.value > 0:
            return buffer.raw[:bytes_read.value]
        return b''

    def readline(self):
        line = b''
        while True:
            char = self.read(1)
            if not char:
                break
            if char == b'\n':
                break
            line += char
        return line

    def flush(self):
        if self.is_open():
            FlushFileBuffers(self.handle)

    def in_waiting(self):
        pass


def list_ports():
    ports = []
    for i in range(1, 256):
        port_name = f"COM{i}"
        try:
            sp = SerialPort(port_name)
            if sp.open():
                ports.append(port_name)
                sp.close()
        except:
            pass
    return ports