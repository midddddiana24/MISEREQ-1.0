$ErrorActionPreference = 'Stop'

$projectPath = Split-Path -Parent $PSScriptRoot
$phpPath = 'C:\xampp_new\php\php.exe'
$logDirectory = Join-Path $projectPath 'storage\logs'
$today = (Get-Date).Date
$reportPath = Join-Path $logDirectory "backup-automatic-verification-$($today.ToString('yyyyMMdd')).log"
$healthUrl = 'http://localhost/mis-service-request/mis-service-request/public/health'

function Show-BackupNotification {
    param(
        [Parameter(Mandatory = $true)][string] $Title,
        [Parameter(Mandatory = $true)][string] $Message
    )

    try {
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.UI.Notifications.ToastNotification, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

        $escapedTitle = [Security.SecurityElement]::Escape($Title)
        $escapedMessage = [Security.SecurityElement]::Escape($Message)
        $toastXml = @"
<toast>
  <visual>
    <binding template="ToastGeneric">
      <text>$escapedTitle</text>
      <text>$escapedMessage</text>
    </binding>
  </visual>
</toast>
"@
        $xml = [Windows.Data.Xml.Dom.XmlDocument]::new()
        $xml.LoadXml($toastXml)
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
        [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Microsoft.WindowsPowerShell').Show($toast)
    } catch {
        # Some Windows editions reject unpackaged PowerShell toast identities.
        # Fall back to a user-session popup; the Laravel command has already
        # written the report and emitted the warning to Sentry when unhealthy.
        $shell = New-Object -ComObject WScript.Shell
        $icon = if ($verificationExit -eq 0) { 64 } else { 48 }
        [void] $shell.Popup($Message, 15, $Title, $icon)
    }
}

Set-Location -LiteralPath $projectPath
$output = & $phpPath artisan system:verify-backup `
    --health-url=$healthUrl `
    --max-age-hours=24 `
    --report=$reportPath 2>&1
$verificationExit = $LASTEXITCODE

if ($verificationExit -eq 0) {
    $message = "PASS: a valid backup covers the prior 24 hours and /health reports backup freshness."
} else {
    $message = "ALERT: MISEREQ daily backup verification failed. Check $reportPath and Sentry."
}

Show-BackupNotification -Title 'MISEREQ backup check' -Message $message
exit $verificationExit
