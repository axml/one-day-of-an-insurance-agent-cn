# One Day of an Insurance Agent 汉化补丁 · 应用脚本
# 依赖：仅 Windows 自带 PowerShell，无需 Python / .NET SDK
$ErrorActionPreference = 'Stop'

$ORIG_SHA = 'ed29bb15cd6f88cd6ffcbd84ffeed17c275885054baa51cd349dacf3eb3a49b8'
$ZH_SHA   = '19326ec649204b8a344f4595c1ce49ffb6766e2d40e7219d826ed76e28d5e101'
$PATCH_SHA = '0b85c3e682d89c5d7cfd140bbeadb651ed104769ad5ccbb31cbdf466ead43a75'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$patchPath = Join-Path $here '汉化补丁.ihp'

$game = 'C:\Program Files (x86)\Steam\steamapps\common\One Day of an Insurance Agent\OneDayOfAnInsuranceAgent_Win64\One Day of an Insurance Agent_Data'
if ($args.Count -ge 1 -and $args[0]) { $game = $args[0] }
$target = Join-Path $game 'resources.assets'
$backup = Join-Path $game 'resources.assets.orig'

function Get-Sha([string]$p) {
    return (Get-FileHash -Path $p -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Pause-IfInteractive {
    try { $null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown') } catch { }
}

Write-Host '=== One Day of an Insurance Agent 汉化补丁 v1.0 ===' -ForegroundColor Cyan

if (-not (Test-Path $patchPath)) { throw "找不到补丁文件：$patchPath" }
if (-not (Test-Path $target))   { throw "找不到游戏资源：$target`n请确认游戏已安装，或把游戏 Data 目录路径作为参数传入。" }
if ((Get-Sha $patchPath) -ne $PATCH_SHA) { throw '补丁文件校验失败，可能下载不完整，请重新下载。' }

# 关闭正在运行的游戏
Get-Process -Name 'One Day of an Insurance Agent' -ErrorAction SilentlyContinue | Stop-Process -Force

$curSha = Get-Sha $target
if ($curSha -eq $ZH_SHA) {
    Write-Host '检测到当前已是 v1.0 汉化版，无需重复应用。' -ForegroundColor Green
    Pause-IfInteractive; exit 0
}
if ($curSha -ne $ORIG_SHA) {
    Write-Host "当前 resources.assets 的 SHA256 与已知原版不符：" -ForegroundColor Yellow
    Write-Host "  实际：$curSha"
    Write-Host "  期望：$ORIG_SHA"
    Write-Host '若 Steam 更新过游戏，请先在 Steam 中「验证游戏文件完整性」后再试。' -ForegroundColor Yellow
    Pause-IfInteractive; exit 1
}

# 备份原版（只备一次）
if (-not (Test-Path $backup)) {
    Copy-Item -Path $target -Destination $backup -Force
    Write-Host "已备份原版 -> $backup" -ForegroundColor Green
} else {
    Write-Host '原版备份已存在，跳过备份。'
}

# 读取并应用补丁
$bytes = [System.IO.File]::ReadAllBytes($patchPath)
$magic = [System.Text.Encoding]::ASCII.GetString($bytes, 0, 8)
if ($magic -ne 'IHANHUA1') { throw '补丁格式错误（magic 不匹配）。' }
$count = [BitConverter]::ToUInt32($bytes, 8)
$data = [System.IO.File]::ReadAllBytes($target)
$work = [byte[]]::new($data.Length)
[Array]::Copy($data, $work, $data.Length)
$p = 12
for ($i = 0; $i -lt $count; $i++) {
    $off = [BitConverter]::ToUInt32($bytes, $p); $p += 4
    $len = [BitConverter]::ToUInt32($bytes, $p); $p += 4
    if ($off + $len -gt $work.Length) { throw "补丁区间越界：offset=$off len=$len" }
    [Array]::Copy($bytes, $p, $work, $off, $len); $p += $len
}
if ($p -ne $bytes.Length) { throw "补丁尾部有多余数据（$p / $($bytes.Length)）。" }

# 校验结果后再落盘
$tmp = Join-Path $env:TEMP 'ihanahua_verify.tmp'
[System.IO.File]::WriteAllBytes($tmp, $work)
$newSha = Get-Sha $tmp
Remove-Item $tmp -Force
if ($newSha -ne $ZH_SHA) { throw "生成结果校验失败：$newSha（期望 $ZH_SHA），未写入游戏目录。" }

[System.IO.File]::WriteAllBytes($target, $work)
Write-Host "汉化完成：$target" -ForegroundColor Green
Write-Host "结果 SHA256：$newSha" -ForegroundColor Green
Write-Host ''
Write-Host '现在可以从 Steam 启动游戏。若 Steam 校验过文件导致汉化失效，重新运行本脚本即可。'
Pause-IfInteractive
