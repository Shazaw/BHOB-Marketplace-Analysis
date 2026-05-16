param(
  [string]$ListenAddress = "172.25.176.1",
  [int]$ListenPort = 9223,
  [string]$TargetAddress = "127.0.0.1",
  [int]$TargetPort = 9222
)

$ErrorActionPreference = "Stop"

$listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Parse($ListenAddress), $ListenPort)
$listener.Start()

$pool = [System.Management.Automation.Runspaces.RunspaceFactory]::CreateRunspacePool(1, 32)
$pool.Open()

while ($true) {
  $client = $listener.AcceptTcpClient()
  $ps = [System.Management.Automation.PowerShell]::Create()
  $ps.RunspacePool = $pool
  [void]$ps.AddScript({
    param($Client, $TargetAddress, $TargetPort)
    $target = $null
    try {
      $target = [System.Net.Sockets.TcpClient]::new()
      $target.Connect($TargetAddress, $TargetPort)

      $clientStream = $Client.GetStream()
      $targetStream = $target.GetStream()

      $clientToTarget = $clientStream.CopyToAsync($targetStream)
      $targetToClient = $targetStream.CopyToAsync($clientStream)
      [void][System.Threading.Tasks.Task]::WaitAny($clientToTarget, $targetToClient)
    } catch {
      # Keep the bridge alive if an individual CDP connection closes early.
    } finally {
      if ($target) { $target.Close() }
      if ($Client) { $Client.Close() }
    }
  }).AddArgument($client).AddArgument($TargetAddress).AddArgument($TargetPort)
  [void]$ps.BeginInvoke()
}
