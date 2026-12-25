param($out)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class W { public delegate bool CB(IntPtr h, IntPtr l);
[DllImport("user32.dll")] public static extern bool EnumWindows(CB c, IntPtr l);
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
[DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr d, uint f);
public struct R { public int L,T,Rr,B; }
public static List<IntPtr> All(uint pid){ var l=new List<IntPtr>(); EnumWindows((h,x)=>{uint p; GetWindowThreadProcessId(h,out p); if(p==pid&&IsWindowVisible(h)) l.Add(h); return true;},IntPtr.Zero); return l; } }
"@
$p = Get-Process | ? { $_.ProcessName -like 'ArmaReforgerWorkbench*' } | select -First 1
$i = 0
foreach ($h in [W]::All($p.Id)) { $sb = New-Object System.Text.StringBuilder 200; [void][W]::GetWindowText($h, $sb, 200); $r = New-Object W+R; [void][W]::GetWindowRect($h, [ref]$r); $w = $r.Rr-$r.L; $hh = $r.B-$r.T
 "$i '$($sb.ToString())' $w x $hh"
 if ($w -gt 50 -and $hh -gt 50) { $b = New-Object Drawing.Bitmap $w,$hh; $g = [Drawing.Graphics]::FromImage($b); $d = $g.GetHdc(); [void][W]::PrintWindow($h, $d, 2); $g.ReleaseHdc($d); $b.Save("$out$i.png") }; $i++ }
