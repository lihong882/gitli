# -*- coding: utf-8 -*-
"""读别的进程的命令行和环境变量（x64 PEB 方式），用来弄清便携启动器是怎么拉起桌宠的。"""
import ctypes
from ctypes import wintypes

ntdll = ctypes.windll.ntdll
k32 = ctypes.windll.kernel32


class PBI(ctypes.Structure):
    _fields_ = [("Reserved1", ctypes.c_void_p), ("PebBaseAddress", ctypes.c_void_p),
                ("Reserved2", ctypes.c_void_p * 2), ("UniqueProcessId", ctypes.c_void_p),
                ("Reserved3", ctypes.c_void_p)]


class UNICODE_STRING(ctypes.Structure):
    _fields_ = [("Length", ctypes.c_ushort), ("MaximumLength", ctypes.c_ushort),
                ("Buffer", ctypes.c_void_p)]


def _read(h, addr, size):
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_size_t()
    ok = k32.ReadProcessMemory(h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got))
    if not ok:
        raise OSError("ReadProcessMemory 失败 %d" % ctypes.get_last_error())
    return buf.raw[:got.value]


def proc_info(pid):
    h = k32.OpenProcess(0x0410, False, pid)   # QUERY_INFORMATION | VM_READ
    if not h:
        raise OSError("OpenProcess 失败")
    try:
        pbi = PBI()
        ret = ctypes.c_ulong()
        status = ntdll.NtQueryInformationProcess(h, 0, ctypes.byref(pbi),
                                                ctypes.sizeof(pbi), ctypes.byref(ret))
        if status != 0:
            raise OSError("NtQueryInformationProcess %d" % status)
        peb = int(pbi.PebBaseAddress or 0)
        params = int.from_bytes(_read(h, peb + 0x20, 8), "little")
        # ProcessParameters: CommandLine 在 +0x70，Environment 在 +0x80 (UNICODE_STRING)
        cmd = UNICODE_STRING.from_buffer_copy(_read(h, params + 0x70, ctypes.sizeof(UNICODE_STRING)))
        env = UNICODE_STRING.from_buffer_copy(_read(h, params + 0x80, ctypes.sizeof(UNICODE_STRING)))
        cmdline = _read(h, int(cmd.Buffer), cmd.Length).decode("utf-16-le", "replace") if cmd.Buffer else ""
        envraw = _read(h, int(env.Buffer), env.Length).decode("utf-16-le", "replace") if env.Buffer else ""
        return cmdline, [x for x in envraw.split("\0") if x]
    finally:
        k32.CloseHandle(h)


if __name__ == "__main__":
    import sys
    pid = int(sys.argv[1])
    cmdline, env = proc_info(pid)
    print("命令行:", cmdline)
    print("环境变量（部分）:")
    for e in env:
        if e.split("=", 1)[0].upper() in ("PORTABLE_EXECUTABLE_DIR", "PORTABLE_EXECUTABLE_FILE",
                                          "PORTABLE_EXECUTABLE_APP_FILENAME", "ELECTRON_RUN_AS_NODE",
                                          "ELECTRON_NO_ATTACH_CONSOLE", "APPDATA", "TEMP", "TMP",
                                          "USERPROFILE", "PATH".lower(), "PET_DATA_DIR"):
            print("   ", e[:200])
    print("环境变量条数:", len(env))
