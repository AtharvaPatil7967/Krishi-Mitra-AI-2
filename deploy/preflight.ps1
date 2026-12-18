$ErrorActionPreference='Stop'
$os=Get-CimInstance Win32_OperatingSystem
$cpu=Get-CimInstance Win32_Processor | Select-Object -First 1
$disk=Get-PSDrive -Name D
$ports=@(Get-NetTCPConnection -State Listen | Where-Object {$_.LocalPort -in 55432,55439,18130,18080,18443,8000,5173} | Select-Object LocalAddress,LocalPort)
$services=@(Get-Service -Name '*postgres*','*docker*','nginx' -ErrorAction SilentlyContinue | Select-Object Name,@{n='state';e={$_.Status.ToString()}})
$tools=@{}
foreach($name in 'docker','docker-compose','podman','nginx','wsl','node','pwsh'){
 $tools[$name]=[bool](Get-Command $name -CommandType Application -ErrorAction SilentlyContinue)
}
$wsl='absent'
if($tools.wsl){
 $result=& wsl.exe --status 2>&1
 $wsl=$LASTEXITCODE
}
[ordered]@{os=$os.Caption;version=$os.Version;freeMiB=[math]::Floor($os.FreePhysicalMemory/1024);ramMiB=[math]::Floor($os.TotalVisibleMemorySize/1024)
freeGiB=[math]::Round($disk.Free/1GB,2);cpu=$cpu.Name;logical=$cpu.NumberOfLogicalProcessors;virtualization=$cpu.VirtualizationFirmwareEnabled
wsl_status=$wsl;tools=$tools;ports=$ports;services=$services;dockerPipe=Test-Path '\\.\pipe\docker_engine'
openssl=(& 'C:\Program Files\Git\usr\bin\openssl.exe' version);node=(& node -v);pwsh=$PSVersionTable.PSVersion.ToString()} | ConvertTo-Json -Depth 5

