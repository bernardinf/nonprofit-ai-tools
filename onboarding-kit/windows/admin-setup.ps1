# admin-setup.ps1  -  the onboarding kit, Part 1, Windows.
# Run once, in the everyday account, in a PowerShell window opened as administrator.
# It brings this computer to the state the kit needs and writes what it found to
# admin-report.txt beside itself. It asks for one thing: the new account's password,
# typed in this window. It is safe to run again: every step checks before it acts.
#
#   1. A standard account (AI-land), in Users, not in Administrators.
#   2. Git for Windows, for all users.
#   3. Python 3.14, for all users, with pypdf, openpyxl, python-docx, python-pptx.
#   4. C:\Users\Public\Handoff, with the kit's files copied into it.
#   5. No folder at the top of your home folder readable by other accounts.
#
# Nothing is deleted. Nothing outside these five items is changed.

param(
    [string]$AccountName = "AI-land",
    [string]$HomePath = $env:USERPROFILE
)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$report = Join-Path $here "admin-report.txt"
"admin-setup report, $(Get-Date -Format 'yyyy-MM-dd HH:mm'), account $AccountName, home $HomePath" | Set-Content $report
function Say($status, $text) {
    $line = "{0,-5} {1}" -f $status, $text
    Write-Host $line
    Add-Content $report $line
}

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) {
    Say "FAIL" "This window is not running as administrator. Close it and open the script as administrator."
    Read-Host "Press Enter to close"; exit 1
}

# The kit must sit inside the home folder this window sees. In a window opened with
# another person's administrator name, that home is theirs, and part 5 would close
# the wrong one and call it done.
$homeFull = [IO.Path]::GetFullPath($HomePath).TrimEnd('\')
if (-not $here.StartsWith($homeFull + '\', [StringComparison]::OrdinalIgnoreCase)) {
    Say "FAIL" "This script is in $here, which is not inside the home folder this window sees ($homeFull). That happens when the window was opened with another person's administrator name. Nothing was changed. Your everyday account must itself be an administrator of this computer; ask whoever manages the machine."
    Read-Host "Press Enter to close"; exit 1
}

# ---- 1. The account ---------------------------------------------------------
$user = Get-LocalUser -Name $AccountName -ErrorAction SilentlyContinue
if (-not $user) {
    Write-Host ""
    Write-Host "Choose a password for the new account '$AccountName'. Write it down somewhere safe."
    # Some computers have a rule for how short a password may be. It is the fourth
    # line of 'net accounts'; read the number at its end. If the line cannot be read,
    # the script says nothing and Windows applies its rule as before.
    $minLen = 0
    try { $na = @(net accounts 2>$null); if ($na.Count -gt 3 -and $na[3] -match '(\d+)\s*$') { $minLen = [int]$Matches[1] } } catch { $minLen = 0 }
    if ($minLen -gt 1) { Write-Host "This computer requires a password of at least $minLen characters." }
    $p1 = Read-Host "Password" -AsSecureString
    $p2 = Read-Host "Type it again" -AsSecureString
    $b1 = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($p1))
    $b2 = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($p2))
    if ($b1 -ne $b2 -or -not $b1) {
        Say "FAIL" "The two passwords did not match, or were empty. Run the script again."
        Read-Host "Press Enter to close"; exit 1
    }
    if ($b1.Length -lt $minLen) {
        Say "FAIL" "That password is shorter than the $minLen characters this computer requires. Nothing was changed. Run the script again."
        Read-Host "Press Enter to close"; exit 1
    }
    $b1 = $null; $b2 = $null
    try {
        New-LocalUser -Name $AccountName -Password $p1 -FullName $AccountName -Description "Account for AI work" -ErrorAction Stop | Out-Null
    } catch {
        Say "FAIL" "Could not create the account: $($_.Exception.Message)"
        Read-Host "Press Enter to close"; exit 1
    }
}
Add-LocalGroupMember -SID "S-1-5-32-545" -Member $AccountName -ErrorAction SilentlyContinue
Set-LocalUser -Name $AccountName -PasswordNeverExpires $true
# Is the account in Administrators? Asked two ways, because the usual command
# (Get-LocalGroupMember) stops with an error on some work computers. First the
# group's members by their ids; if that gives nothing, the 'net localgroup' list.
# $null means neither way answered, and that is a FAIL, never an OK.
function InAdministrators($name) {
    $sid = (Get-LocalUser -Name $name -ErrorAction SilentlyContinue).SID.Value
    $group = (New-Object Security.Principal.SecurityIdentifier 'S-1-5-32-544').Translate([Security.Principal.NTAccount]).Value.Split('\')[-1]
    if ($sid) {
        try {
            $g = [ADSI]"WinNT://$env:COMPUTERNAME/$group,group"
            $sids = @($g.psbase.Invoke('Members') | ForEach-Object {
                $bytes = $_.GetType().InvokeMember('objectSid', 'GetProperty', $null, $_, $null)
                (New-Object Security.Principal.SecurityIdentifier($bytes, 0)).Value
            })
            if ($sids.Count -gt 0) { return ($sids -contains $sid) }
        } catch { }
    }
    $out = @(net localgroup $group 2>$null)
    if ($LASTEXITCODE -eq 0) {
        $at = [array]::FindIndex([string[]]$out, [Predicate[string]]{ param($l) $l -match '^-{10,}' })
        if ($at -ge 0) {
            $members = @($out[($at + 1)..($out.Count - 1)] | ForEach-Object { $_.Trim() } | Where-Object { $_ })
            if ($members.Count -gt 0) { return ($members -contains $name -or $members -contains "$env:COMPUTERNAME\$name") }
        }
    }
    return $null
}
$isAdmin = InAdministrators $AccountName
if ($null -eq $isAdmin) {
    Say "FAIL" "Could not find out whether $AccountName is an administrator: this computer did not list the members of its Administrators group. Do not go on until someone who manages the machine has confirmed that $AccountName is a standard user."
} elseif ($isAdmin) {
    Say "FAIL" "The account $AccountName is an administrator. It must not be. Remove it from Administrators before going on."
} else {
    Say "OK" "Account $AccountName exists, is a standard user, and is not an administrator."
}

# ---- 2. Git for all users ---------------------------------------------------
$gitExe = "C:\Program Files\Git\cmd\git.exe"
if (-not (Test-Path $gitExe)) {
    Write-Host "Installing Git for all users (a few minutes)..."
    winget install --id Git.Git -e --scope machine --silent --accept-package-agreements --accept-source-agreements
}
if (Test-Path $gitExe) { Say "OK" "Git for all users: $(& $gitExe --version)" }
else { Say "FAIL" "Git is not installed for all users. Install it from git-scm.com/downloads/win with right-click, Run as administrator, accepting every default, then run this script again." }

# ---- 3. Python 3.14 for all users, and the four libraries ---------------------
$py = "C:\Program Files\Python314\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "Installing Python 3.14 for all users (a few minutes)..."
    winget install --id Python.Python.3.14 -e --scope machine --silent --accept-package-agreements --accept-source-agreements
}
if (-not (Test-Path $py)) {
    $url = "https://www.python.org/ftp/python/3.14.10/python-3.14.10-amd64.exe"
    $inst = Join-Path $env:TEMP "python-3.14-amd64.exe"
    try {
        Invoke-WebRequest $url -OutFile $inst -UseBasicParsing -ErrorAction Stop
        Start-Process $inst -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1 Include_launcher=1" -Wait
    } catch { }
}
if (Test-Path $py) {
    Say "OK" "Python for all users: $(& $py --version)"
    & $py -m pip install --quiet pypdf openpyxl python-docx python-pptx
    $loc = (& $py -m pip show pypdf 2>$null | Select-String "^Location:").ToString()
    if ($loc -match "Program Files\\Python314") { Say "OK" "The four libraries are installed for every account. $loc" }
    else { Say "FAIL" "The libraries are not under C:\Program Files\Python314. pip reports: $loc" }
} else {
    Say "FAIL" "Python 3.14 is not installed for all users. Install it from python.org (version 3.14, 'Install for all users' ticked), then run this script again."
}

# ---- 4. Handoff, with the kit's files -----------------------------------------
$handoff = "C:\Users\Public\Handoff"
New-Item -ItemType Directory $handoff -Force | Out-Null
# The script copies what sits beside it, in the folder the zip was unzipped into: the
# two inner zips, the guide, the setup file for Claude and Start here. It refuses to
# copy from a folder that holds a person's other files.
$copied = @()
$leaf = Split-Path -Leaf $here
if (@('Downloads','Desktop','Documents') -contains $leaf -or $here -eq $homeFull) {
    Say "FAIL" "This script is loose in $here, among your other files, so nothing was copied to Handoff. Put it back in the folder that unzipping made, with starter.zip and redaction-tool.zip, and run it again from there."
} else {
    Get-ChildItem $here -File | Where-Object { $_.Name -notlike "admin-*" -and $_.Name -notlike "onboarding-kit*.zip" } | ForEach-Object {
        Copy-Item $_.FullName $handoff -Force; $copied += $_.Name
        Unblock-File -Path (Join-Path $handoff $_.Name) -ErrorAction SilentlyContinue   # a downloaded file carries a mark that makes Windows warn before running it
    }
    if (-not ($copied -contains "starter.zip" -and $copied -contains "redaction-tool.zip")) {
        Say "FAIL" "Handoff exists, but starter.zip or redaction-tool.zip was not beside this script. Copied: $($copied -join ', ')"
    } else {
        Say "OK" "Handoff exists and holds: $($copied -join ', ')"
    }
    if (-not ($copied -like "Onboarding kit*.pdf")) {
        Say "NOTE" "The guide (Onboarding kit, a PDF) was not beside this script. You need it in the new account: copy it into $handoff before you switch accounts."
    }
}

# ---- 5. The home folder, closed to other accounts ------------------------------
$open = @('S-1-5-32-545','S-1-1-0','S-1-5-11','S-1-5-4')
function OpenFolders {
    Get-ChildItem $HomePath -Directory -Force -ErrorAction SilentlyContinue | ForEach-Object {
        try {
            $r = (Get-Acl $_.FullName).GetAccessRules($true,$true,[System.Security.Principal.SecurityIdentifier])
            if ($r | Where-Object { $_.AccessControlType -eq 'Allow' -and $open -contains $_.IdentityReference.Value }) { $_.FullName }
        } catch { }
    }
}
$found = @(OpenFolders)
foreach ($f in $found) {
    icacls "$f" /remove:g *S-1-5-32-545 *S-1-1-0 *S-1-5-11 *S-1-5-4 | Out-Null
}
$left = @(OpenFolders)
if ($left.Count -eq 0) {
    if ($found.Count -gt 0) { Say "OK" "Closed to other accounts: $($found -join '; ')" }
    Say "OK" "No folder at the top of $HomePath is readable by other accounts."
} else {
    Say "FAIL" "Still readable by other accounts: $($left -join '; ')"
}
$drives = (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Root -ne "C:\" -and $_.Used -gt 0 } | ForEach-Object { $_.Root })
if ($drives) { Say "NOTE" "Other drives on this computer ($($drives -join ', ')) are often readable by every account. If one holds anything about people, ask before going on." }

Add-Content $report "END"
Write-Host ""
Write-Host "Finished. The report is in admin-report.txt. Go back to Claude and say: done."
Read-Host "Press Enter to close this window"
