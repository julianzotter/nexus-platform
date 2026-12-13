#requires -Version 7.0
# Lokaler Befund. Keine Änderungen, keine Ausgabe von Werten oder Pfaden.
[CmdletBinding()]
param([switch]$ProbeOllama)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$names = @(
    'DeepSeek_Bridge', 'NEXUS_MCP', 'NEXUS_WORK', 'OneDrive',
    'PERPLEXITY_API_KEY', 'OPENAI_API_KEY', 'OLLAMA_HOST', 'GEMINI_API_KEY',
    'DEEPSEEK_API_KEY', 'CLAUDE_API_KEY', 'ANTHROPIC_API_KEY',
    'NEXUS_MCP_ROOT', 'NEXUS_WORK_ROOT', 'NEXUS_SSOT_ROOT', 'NEXUS_REPO_ROOT'
)
$present = [ordered]@{}
foreach ($name in $names) {
    $present[$name] = -not [string]::IsNullOrWhiteSpace(
        [Environment]::GetEnvironmentVariable($name, 'Process')
    )
}
$writeEnabled = [Environment]::GetEnvironmentVariable('NEXUS_MCP_WRITE', 'Process') -ceq '1'
$missing = @('NEXUS_MCP_ROOT', 'NEXUS_WORK_ROOT') | Where-Object { -not $present[$_] }
$ollama = 'SKIPPED'
if ($ProbeOllama) {
    $handler = [System.Net.Http.HttpClientHandler]::new()
    $handler.UseProxy = $false
    $handler.AllowAutoRedirect = $false
    $handler.UseCookies = $false
    $client = [System.Net.Http.HttpClient]::new($handler)
    $client.Timeout = [TimeSpan]::FromSeconds(3)
    $client.MaxResponseContentBufferSize = 16384
    $reply = $null
    try {
        $reply = $client.GetAsync('http://127.0.0.1:11434/api/version').GetAwaiter().GetResult()
        $ollama = 'INVALID_RESPONSE'
        if ([int]$reply.StatusCode -eq 200) {
            $body = $reply.Content.ReadAsStringAsync().GetAwaiter().GetResult() | ConvertFrom-Json -AsHashtable
            if (($body -is [System.Collections.IDictionary]) -and
                ($body['version'] -is [string]) -and
                (-not [string]::IsNullOrWhiteSpace($body['version']))) {
                $ollama = 'VERSION_RESPONSE_OK'
            }
        }
    } catch {
        $ollama = 'PROBE_FAILED'
    } finally {
        if ($null -ne $reply) { $reply.Dispose() }
        $client.Dispose()
    }
}
[ordered]@{
    utc = [DateTime]::UtcNow.ToString('o')
    scope = 'PROCESS_ONLY'
    present = $present
    missingExplicitRoots = @($missing | Where-Object { $_ })
    bridgeWriteRequested = $writeEnabled
    ollamaLoopback = $ollama
    releaseChecked = $false
} | ConvertTo-Json -Depth 4
