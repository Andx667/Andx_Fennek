param($out)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class W{[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();
public delegate bool E(IntPtr h,IntPtr p);[DllImport("user32.dll")]public static extern bool EnumWindows(E e,IntPtr p);[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint id);[DllImport("user32.dll")]public static extern bool IsWindowVisible(IntPtr h);[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,System.Text.StringBuilder s,int n);}
"@
[W]::SetProcessDPIAware()|Out-Null
$ids=(Get-CimInstance Win32_Process|?{$_.CommandLine -like '*Andx_Fennek_workbench.ini*' -and $_.Name -like '*Workbench*'}).ProcessId
$script:i=0
[W]::EnumWindows({param($h,$p) $id=0;[W]::GetWindowThreadProcessId($h,[ref]$id)|Out-Null
 if($ids -contains $id -and [W]::IsWindowVisible($h)){ $r=New-Object W+R;[W]::GetWindowRect($h,[ref]$r)|Out-Null;$w=$r.Rt-$r.L;$hh=$r.B-$r.T;$t=New-Object Text.StringBuilder 200;[W]::GetWindowText($h,$t,200)|Out-Null
 "$($script:i) $w x $hh $t"; if($w -gt 200){$b=New-Object Drawing.Bitmap $w,$hh;$g=[Drawing.Graphics]::FromImage($b);$d=$g.GetHdc();[W]::PrintWindow($h,$d,2)|Out-Null;$g.ReleaseHdc($d);$b.Save("$out$($script:i).png")};$script:i++}
 $true},[IntPtr]::Zero)|Out-Null
