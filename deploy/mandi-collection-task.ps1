# Return an unregistered, disabled task definition for one bounded Pune diagnostic.
[CmdletBinding()]
param(
    [string]$Python = '.local/stage13-final/Scripts/python.exe'
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$interpreter = if ([IO.Path]::IsPathRooted($Python)) { $Python } else { Join-Path $root $Python }
$interpreter = (Resolve-Path -LiteralPath $interpreter).Path
$collector = (Resolve-Path -LiteralPath (Join-Path $root 'scripts/mandi_collect.py')).Path
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$command = [Security.SecurityElement]::Escape($interpreter)
$arguments = [Security.SecurityElement]::Escape('"' + $collector + '" --dry-run')
$directory = [Security.SecurityElement]::Escape($root)
[xml]@"
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Bounded Pune mandi diagnostic. Await review before activation.</Description></RegistrationInfo>
  <Triggers />
  <Principals>
    <Principal id="Operator">
      <UserId>$user</UserId>
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <Enabled>false</Enabled>
    <ExecutionTimeLimit>PT10M</ExecutionTimeLimit>
  </Settings>
  <Actions Context="Operator">
    <Exec>
      <Command>$command</Command>
      <Arguments>$arguments</Arguments>
      <WorkingDirectory>$directory</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"@
