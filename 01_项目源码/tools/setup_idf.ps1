# Reusable ESP-IDF environment setup (matches the VSCode ESP-IDF extension layout)
$env:IDF_TOOLS_PATH = "C:\Espressif"
$env:IDF_PYTHON_ENV_PATH = "C:\Espressif\python_env\idf6.1_py3.11_env"
$env:IDF_PATH = "C:\esp\v6.1\esp-idf"
$env:PYTHONUTF8 = "1"
$pythonExe = "$env:IDF_PYTHON_ENV_PATH\Scripts\python.exe"
if ($env:IDF_TOOLS_EXPORTS_ALREADY -ne "1") {
    $out = & $pythonExe "$env:IDF_PATH\tools\activate.py" --export 2>&1
    $activatePath = ($out | Select-Object -Last 1)
    if (-not (Test-Path $activatePath)) {
        Write-Error "Could not locate ESP-IDF activation script. Output: $out"
        exit 1
    }
    . $activatePath
    $env:IDF_TOOLS_EXPORTS_ALREADY = "1"
}
# The default activation exported the xtensa toolchain only; add the RISC-V
# toolchain (required for esp32c3) to the path as well.
$riscvBase = "C:\Espressif\tools\riscv32-esp-elf"
$riscvTool = Get-ChildItem $riscvBase -Directory -Filter "esp-*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
if ($riscvTool) {
    $riscvBin = Join-Path $riscvTool.FullName "riscv32-esp-elf\bin"
    if ((Test-Path $riscvBin) -and ($env:PATH -notlike "*$riscvBin*")) { $env:PATH = "$riscvBin;$env:PATH" }
}
$riscvGdbBase = "C:\Espressif\tools\riscv32-esp-elf-gdb"
$riscvGdbTool = Get-ChildItem $riscvGdbBase -Directory -Filter "*_*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | Select-Object -First 1
if ($riscvGdbTool) {
    $riscvGdbBin = Join-Path $riscvGdbTool.FullName "riscv32-esp-elf-gdb\bin"
    if ((Test-Path $riscvGdbBin) -and ($env:PATH -notlike "*$riscvGdbBin*")) { $env:PATH = "$riscvGdbBin;$env:PATH" }
}
# Shell PATH changes don't reach child processes here, so export full PATH separately.
$env:IDF_FULL_PATH = $env:PATH
# Git safe.directory for the ESP-IDF repo (sandbox runs under a different account)
$env:GIT_CONFIG_COUNT = "1"
$env:GIT_CONFIG_KEY_0 = "safe.directory"
$env:GIT_CONFIG_VALUE_0 = "C:/esp/v6.1/esp-idf"
Write-Output "ESP-IDF environment ready: $(idf.py --version 2>&1 | Select-String 'ESP-IDF v')"
Write-Output "riscv toolchain on PATH: $([bool](($env:IDF_FULL_PATH -split ';') | Where-Object { $_ -match 'riscv32-esp-elf\\bin' }))"
