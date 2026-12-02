# DPI-aware screen capture + click helper.
# Usage: pwsh -File screen.ps1 shot <out.png>
#        pwsh -File screen.ps1 click <x> <y>
#        pwsh -File screen.ps1 dblclick <x> <y>
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -Namespace WI -Name U -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
[DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, System.IntPtr e);
[DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(System.IntPtr ctx);
[DllImport("user32.dll")] public static extern int GetSystemMetrics(int idx);
'@

# -4 = DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2
[void][WI.U]::SetProcessDpiAwarenessContext([IntPtr](-4))

$mode = $args[0]
if ($mode -eq 'shot') {
  $out = $args[1]
  $w = [WI.U]::GetSystemMetrics(0); $h = [WI.U]::GetSystemMetrics(1)
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
  $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  "shot $out ${w}x${h}"
} elseif ($mode -eq 'click' -or $mode -eq 'dblclick') {
  $x = [int]$args[1]; $y = [int]$args[2]
  [void][WI.U]::SetCursorPos($x, $y)
  Start-Sleep -Milliseconds 250
  [WI.U]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero)
  Start-Sleep -Milliseconds 60
  [WI.U]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero)
  if ($mode -eq 'dblclick') {
    Start-Sleep -Milliseconds 80
    [WI.U]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero)
    Start-Sleep -Milliseconds 60
    [WI.U]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero)
  }
  "clicked $x,$y"
}
