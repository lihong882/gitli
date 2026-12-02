Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -Namespace WI -Name U -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
[DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, System.IntPtr e);
[DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(System.IntPtr ctx);
[DllImport("user32.dll")] public static extern int GetSystemMetrics(int idx);
'@
[void][WI.U]::SetProcessDpiAwarenessContext([IntPtr](-4))

function Shot($path) {
  $w = [WI.U]::GetSystemMetrics(0); $h = [WI.U]::GetSystemMetrics(1)
  $bmp = New-Object System.Drawing.Bitmap $w, $h
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
}
$x = [int]$args[0]; $y = [int]$args[1]
[void][WI.U]::SetCursorPos($x, $y)
Start-Sleep -Milliseconds 700
Shot $args[2]
[WI.U]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero)
Start-Sleep -Milliseconds 60
[WI.U]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero)
Start-Sleep -Milliseconds 1200
Shot $args[3]
"hover+click done at $x,$y"
