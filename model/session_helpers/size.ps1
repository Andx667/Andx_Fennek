param([int]$w,[int]$h)
Add-Type @"
using System;using System.Runtime.InteropServices;
public class Z{[DllImport("user32.dll")]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int hh,uint f);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();[DllImport("user32.dll")]public static extern bool IsZoomed(IntPtr h);
public delegate bool E(IntPtr h,IntPtr p);[DllImport("user32.dll")]public static extern bool EnumWindows(E e,IntPtr p);[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint id);[DllImport("user32.dll")]public static extern bool IsWindowVisible(IntPtr h);[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,System.Text.StringBuilder s,int n);}
"@
[Z]::SetProcessDPIAware()|Out-Null
$ids=(Get-CimInstance Win32_Process|?{$_.CommandLine -like '*Andx_Fennek_workbench.ini*' -and $_.Name -like '*Workbench*'}).ProcessId
[Z]::EnumWindows({param($a,$p) $id=0;[Z]::GetWindowThreadProcessId($a,[ref]$id)|Out-Null
 if($ids -contains $id -and [Z]::IsWindowVisible($a)){$r=New-Object Z+R;[Z]::GetWindowRect($a,[ref]$r)|Out-Null;$t=New-Object Text.StringBuilder 200;[Z]::GetWindowText($a,$t,200)|Out-Null
 [Console]::WriteLine("$t $($r.L),$($r.T) $($r.Rt-$r.L)x$($r.B-$r.T) max $([Z]::IsZoomed($a))")
 if($w -and "$t" -like '*World Editor*'){[Z]::SetWindowPos($a,[IntPtr]1,$r.L,$r.T,$w,$h,0x10)|Out-Null;[Z]::GetWindowRect($a,[ref]$r)|Out-Null;[Console]::WriteLine("now $($r.Rt-$r.L)x$($r.B-$r.T)")}}
 $true},[IntPtr]::Zero)|Out-Null
