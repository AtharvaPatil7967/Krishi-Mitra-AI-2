param([switch]$Staging, [switch]$Mandi, [Guid]$BackupId = [Guid]::Empty)
$ErrorActionPreference = 'Stop'
$relative = if ($BackupId -ne [Guid]::Empty) { '../../.local/backups/' + $BackupId.ToString('N') } elseif ($Mandi) { '../../.local/mandi-phase-c' } elseif ($Staging) { '../../.local/staging' } else { '../../.local/evaluations' }
$folder = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot $relative))
[IO.Directory]::CreateDirectory($folder) | Out-Null
$item = Get-Item -Force -LiteralPath $folder
if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected report directory link' }
$current = [Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = [Security.AccessControl.DirectorySecurity]::new()
$acl.SetAccessRuleProtection($true, $false)
$inherit = [Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit'
foreach ($id in @($current.Value, 'S-1-5-32-544', 'S-1-5-18') | Select-Object -Unique) {
    $sid = [Security.Principal.SecurityIdentifier]::new($id)
    $rule = [Security.AccessControl.FileSystemAccessRule]::new($sid,'FullControl',$inherit,'None','Allow')
    $acl.AddAccessRule($rule)
}
[IO.Directory]::SetAccessControl($folder,$acl)
$actual = [IO.Directory]::GetAccessControl($folder)
if (-not $actual.AreAccessRulesProtected) { throw 'Private directory ACL was not applied' }
foreach ($rule in $actual.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])) {
    if ($rule.IdentityReference.Value -notin @($current.Value,'S-1-5-32-544','S-1-5-18')) { throw 'Unexpected access to the report directory' }
}
