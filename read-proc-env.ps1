param([Parameter(Mandatory=$true)][int]$ProcessId)

$dbg = @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class ProcEnvReader
{
    [StructLayout(LayoutKind.Sequential)]
    public struct PBI { public IntPtr R1; public IntPtr Peb; public IntPtr R2a; public IntPtr R2b; public IntPtr Pid; public IntPtr R3; }
    [DllImport("ntdll.dll")] public static extern int NtQueryInformationProcess(IntPtr h, int cls, ref PBI pbi, int len, out int ret);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(int a, bool i, int pid);
    [DllImport("kernel32.dll", SetLastError=true)] public static extern bool ReadProcessMemory(IntPtr h, IntPtr a, byte[] b, IntPtr s, out IntPtr r);
    [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
    static byte[] Read(IntPtr h, long addr, int size) { byte[] b = new byte[size]; IntPtr n; if(!ReadProcessMemory(h,(IntPtr)addr,b,(IntPtr)size,out n)) throw new Exception("ReadProcessMemory failed " + Marshal.GetLastWin32Error()); return b; }
    public static string[] Entries(int pid)
    {
        IntPtr h = OpenProcess(0x0410, false, pid);
        if (h == IntPtr.Zero) throw new Exception("OpenProcess failed " + Marshal.GetLastWin32Error());
        try {
            PBI pbi = new PBI(); int ret;
            int st = NtQueryInformationProcess(h, 0, ref pbi, Marshal.SizeOf(pbi), out ret);
            if (st != 0) throw new Exception("NtQueryInformationProcess failed " + st);
            byte[] pp = Read(h, pbi.Peb.ToInt64() + 0x20, 8);
            long pa = BitConverter.ToInt64(pp, 0);
            byte[] ep = Read(h, pa + 0x80, 16);
            long ea = BitConverter.ToInt64(ep, 0);
            int declared = BitConverter.ToInt32(ep, 8);
            int sz = (declared > 0 && declared < 0x40000) ? declared : 0x10000;
            byte[] buf = Read(h, ea, sz);
            string s = Encoding.Unicode.GetString(buf);
            return s.Split('\0');
        } finally { CloseHandle(h); }
    }
}
"@
Add-Type -TypeDefinition $dbg -ErrorAction Stop

try {
    $entries = [ProcEnvReader]::Entries($ProcessId)
    $pathEntry = $entries | Where-Object { $_ -match '^(?i)path=' } | Select-Object -First 1
    Write-Output "=== PID $ProcessId 的 Path ==="
    if ($pathEntry) { Write-Output $pathEntry } else { Write-Output "(未找到 Path 变量)" }
    Write-Output ""
    if ($pathEntry -match '(?i)mingw64') {
        Write-Output "结论: 该进程环境里【有】mingw64 路径 -> 环境已是新的"
    } else {
        Write-Output "结论: 该进程环境里【没有】mingw64 路径 -> 仍是旧环境"
    }
    Write-Output ("Path 条目数: " + (($pathEntry -split ';').Count))
} catch {
    Write-Output ("读取失败: " + $_.Exception.Message)
}
