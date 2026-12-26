# Launches Kimi Code with the World of Codecraft status relay (Herdr).
# The relay (wocc-relay.py) shares this console and reports the session's state to
# herdr-core as OSC 7501; the hooks in ~/.kimi-code/config.toml write the state file.
# Used by the "kimi" entry in ~/.config/herdr-app/programs.json.
$hookDir = "$env:USERPROFILE\.kimi-code\hooks"
$relay = Start-Process -NoNewWindow -PassThru -FilePath python -ArgumentList "`"$hookDir\wocc-relay.py`""
try {
    & "$env:USERPROFILE\.kimi-code\bin\kimi.exe" @args
} finally {
    if ($relay -and -not $relay.HasExited) {
        Stop-Process -Id $relay.Id -Force -ErrorAction SilentlyContinue
    }
}
