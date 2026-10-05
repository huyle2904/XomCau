# Đặt lịch Windows chạy sao_luu.py mỗi ngày 3h sáng (choi-chung/README.md mục Sao lưu và khôi phục).
# Chạy bằng tài khoản Windows đang đăng nhập (cần ~/.xomcau); máy tắt lúc 3h thì chạy bù khi bật lại (StartWhenAvailable).
# Cần PowerShell quyền quản trị (Run as administrator); terminal thường bị "Access is denied".
#   powershell -ExecutionPolicy Bypass -File choi-chung\cong-cu\dat_lich_sao_luu.ps1
$python = (Get-Command python).Source
$script = Join-Path $PSScriptRoot 'sao_luu.py'
$goc = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$a = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $goc
$t = New-ScheduledTaskTrigger -Daily -At 3am
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
Register-ScheduledTask -TaskName 'XomCau sao luu' -Action $a -Trigger $t -Settings $s -Force | Out-Null
$i = Get-ScheduledTaskInfo -TaskName 'XomCau sao luu'
"OK 'XomCau sao luu': $python $script, next run $($i.NextRunTime)"
