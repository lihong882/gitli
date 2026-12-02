$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE '.dsh'
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$archive = Join-Path $root ("_cleanup-$stamp")
$sessRoot = Join-Path $root 'sessions'
$projRoot = Join-Path $root 'storages\session_projcache\sessions'
$wsFile = Join-Path $root 'storages\workspace.json'
$dropWorkspace = '6fc7f9e2-2e39-4561-89fe-3b003863520f'   # C:\Users\li091\.dsh, added by mistake

# --- safety: everything we touch must live under ~\.dsh ---
$rootFull = [System.IO.Path]::GetFullPath($root).TrimEnd('\')
foreach ($p in @($archive, $sessRoot, $projRoot, $wsFile)) {
  $full = [System.IO.Path]::GetFullPath($p)
  if (-not $full.StartsWith($rootFull + '\', [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "refusing: $full is outside $rootFull"
  }
}
Write-Output "root     : $rootFull"
Write-Output "archive  : $archive"

# --- 1. classify sessions by on-disk size ---
$empty = @()
$kept = @()
foreach ($bucket in Get-ChildItem $sessRoot -Directory) {
  foreach ($dir in Get-ChildItem $bucket.FullName -Directory) {
    $bytes = (Get-ChildItem $dir.FullName -Recurse -File | Measure-Object Length -Sum).Sum
    if ($null -eq $bytes) { $bytes = 0 }
    if ($bytes -lt 8000) {
      $empty += [pscustomobject]@{ Id = $dir.Name; Bucket = $bucket.Name; Path = $dir.FullName; Bytes = $bytes }
    } else {
      $kept += $dir.Name
    }
  }
}
Write-Output ("empty sessions : {0}" -f $empty.Count)
Write-Output ("kept sessions  : {0}" -f $kept.Count)

# --- 2. back up the registry then move the empty sessions aside ---
Copy-Item $wsFile "$wsFile.bak-$stamp"
Write-Output "backup         : $wsFile.bak-$stamp"
New-Item -ItemType Directory -Path (Join-Path $archive 'sessions') -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $archive 'projcache') -Force | Out-Null

$movedDirs = 0
$movedProj = 0
foreach ($e in $empty) {
  $dest = Join-Path $archive (Join-Path 'sessions' (Join-Path $e.Bucket $e.Id))
  New-Item -ItemType Directory -Path (Split-Path $dest -Parent) -Force | Out-Null
  Move-Item -LiteralPath $e.Path -Destination $dest -Force
  $movedDirs++

  $proj = Join-Path $projRoot ($e.Id + '.json')
  if (Test-Path $proj) {
    Move-Item -LiteralPath $proj -Destination (Join-Path $archive ('projcache\' + $e.Id + '.json')) -Force
    $movedProj++
  }
}
Write-Output ("moved session dirs : {0}" -f $movedDirs)
Write-Output ("moved projections  : {0}" -f $movedProj)

# --- 3. rewrite the workspace registry ---
$raw = Get-Content $wsFile -Raw -Encoding UTF8
$json = $raw | ConvertFrom-Json
$emptyIds = @($empty | ForEach-Object { $_.Id })

$tables = $json.tables.workspaces
if ($tables.PSObject.Properties.Name -contains $dropWorkspace) {
  $tables.PSObject.Properties.Remove($dropWorkspace)
  Write-Output "removed workspace  : $dropWorkspace (.dsh)"
} else {
  Write-Output "workspace not found: $dropWorkspace"
}

foreach ($prop in @($tables.PSObject.Properties)) {
  $rec = $prop.Value
  $rec.sessionIds = @($rec.sessionIds | Where-Object { $emptyIds -notcontains $_ })
}

$json.global.workspaceIds = @($json.global.workspaceIds | Where-Object { $_ -ne $dropWorkspace })
if ($json.global.workspaceIds -notcontains $json.global.defaultWorkspaceId) {
  throw 'default workspace id disappeared from workspaceIds'
}
$json.global.archivedSessionIds = @($json.global.archivedSessionIds | Where-Object { $emptyIds -notcontains $_ })
if ($json.global.PSObject.Properties.Name -contains 'pinnedSessionIds') {
  $json.global.pinnedSessionIds = @($json.global.pinnedSessionIds | Where-Object { $emptyIds -notcontains $_ })
}

$out = $json | ConvertTo-Json -Depth 12
[System.IO.File]::WriteAllText($wsFile, $out, (New-Object System.Text.UTF8Encoding($false)))

# --- 4. verify ---
$check = Get-Content $wsFile -Raw -Encoding UTF8 | ConvertFrom-Json
Write-Output '--- after ---'
Write-Output ("workspaces : {0}" -f (($check.tables.workspaces.PSObject.Properties | ForEach-Object { $_.Name }) -join ', '))
foreach ($prop in $check.tables.workspaces.PSObject.Properties) {
  Write-Output ("  {0,-20} sessions={1}" -f $prop.Value.title, @($prop.Value.sessionIds).Count)
}
Write-Output ("archived   : {0}" -f @($check.global.archivedSessionIds).Count)
Write-Output ("default    : {0}" -f $check.global.defaultWorkspaceId)
