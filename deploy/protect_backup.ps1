# Windows-only authenticated backup stream. Keys never travel through stdout or arguments.
param([Parameter(Mandatory)][ValidateSet('seal','open','wrong-key')][string]$Mode,
      [Parameter(Mandatory)][Guid]$Id)
$ErrorActionPreference='Stop'
$folder=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../.local/evaluations/phase-k4/keys'))
$keyFile=Join-Path $folder ($Id.ToString('N')+'.dpapi')
$raw=$null
$cipher=$null
$inputBuffer=[IO.MemoryStream]::new()
try {
    $null=[IO.Directory]::CreateDirectory($folder)
    if ((Get-Item -LiteralPath $folder).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'link' }
    $allowed=@([Security.Principal.WindowsIdentity]::GetCurrent().User.Value,'S-1-5-32-544','S-1-5-18')
    foreach($rule in (Get-Acl -LiteralPath $folder).GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){
        if($rule.IdentityReference.Value -notin $allowed){throw 'permissions'}
    }
    [Console]::OpenStandardInput().CopyTo($inputBuffer)
    $bytes=$inputBuffer.ToArray()
    $aad=[Text.Encoding]::ASCII.GetBytes('KM-AESGCM-v1-'+$Id.ToString('N'))
    $scope=[Security.Cryptography.DataProtectionScope]::CurrentUser
    $sink=[Console]::OpenStandardOutput()
    if($Mode -eq 'seal'){
        $raw=[Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
        $nonce=[Security.Cryptography.RandomNumberGenerator]::GetBytes(12)
        $cipher=[Security.Cryptography.AesGcm]::new($raw,16)
        $encrypted=[byte[]]::new($bytes.Length)
        $tag=[byte[]]::new(16)
        $cipher.Encrypt($nonce,$bytes,$encrypted,$tag,$aad)
        $wrapped=[Security.Cryptography.ProtectedData]::Protect($raw,$aad,$scope)
        $stream=[IO.File]::Open($keyFile,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write)
        try {$stream.Write($wrapped,0,$wrapped.Length)} finally {$stream.Dispose()}
        foreach($chunk in @($nonce,$tag,$encrypted)){$sink.Write($chunk,0,$chunk.Length)}
    } else {
        if($bytes.Length -le 28){throw 'incomplete'}
        [byte[]]$nonce=$bytes[0..11]
        [byte[]]$tag=$bytes[12..27]
        $encrypted=[byte[]]::new($bytes.Length-28)
        [Array]::Copy($bytes,28,$encrypted,0,$encrypted.Length)
        $raw=[Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes($keyFile),$aad,$scope)
        if($Mode -eq 'wrong-key'){$raw=[Security.Cryptography.RandomNumberGenerator]::GetBytes(32)}
        $cipher=[Security.Cryptography.AesGcm]::new($raw,16)
        $plain=[byte[]]::new($encrypted.Length)
        $cipher.Decrypt($nonce,$encrypted,$tag,$plain,$aad)
        $sink.Write($plain,0,$plain.Length)
    }
    $sink.Flush()
} catch {
    if ($_.Exception.GetBaseException() -is [Security.Cryptography.AuthenticationTagMismatchException]) {exit 42}
    [Console]::Error.WriteLine('Backup protection failed. '+$_.Exception.GetType().Name)
    exit 1
} finally {
    if($cipher){$cipher.Dispose()}
    if($raw){[Array]::Clear($raw,0,$raw.Length)}
    $inputBuffer.Dispose()
}

