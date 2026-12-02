$ErrorActionPreference = 'Continue'
$log = 'C:\Users\li091\Documents\deepseek-harness\default-workspace\firewall-chrome.log'
Start-Transcript -Path $log -Force | Out-Null

$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
Write-Output "Chrome exists: $(Test-Path $chrome)"

# 1) Disable any BLOCK rules that target chrome.exe (block wins over allow in Windows Firewall)
$blockRules = @()
foreach ($r in (Get-NetFirewallRule -ErrorAction SilentlyContinue)) {
    if ($r.Action -eq 'Block') {
        $f = $r | Get-NetFirewallApplicationFilter -ErrorAction SilentlyContinue
        if ($f -and $f.Program -like '*chrome*') {
            $blockRules += $r
            Disable-NetFirewallRule -Name $r.Name -ErrorAction SilentlyContinue
            Write-Output "Disabled block rule: $($r.DisplayName) [$($r.Direction)]"
        }
    }
}
if ($blockRules.Count -eq 0) { Write-Output 'No blocking rule found for Chrome.' }

# 2) Create allow rules (remove old ones with the same names first)
foreach ($n in 'Google Chrome (Allow In)','Google Chrome (Allow Out)') {
    Get-NetFirewallRule -DisplayName $n -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue
}

New-NetFirewallRule -DisplayName 'Google Chrome (Allow In)'  -Program $chrome -Direction Inbound  -Action Allow -Profile Any -Protocol Any | Out-Null
New-NetFirewallRule -DisplayName 'Google Chrome (Allow Out)' -Program $chrome -Direction Outbound -Action Allow -Profile Any -Protocol Any | Out-Null
Write-Output 'Created allow rules (In/Out, all profiles).'

# 3) Show final state
Get-NetFirewallRule -DisplayName '*Chrome*' -ErrorAction SilentlyContinue |
    Select-Object DisplayName, Enabled, Direction, Action, Profile |
    Format-Table -AutoSize | Out-String | Write-Output

Stop-Transcript | Out-Null
