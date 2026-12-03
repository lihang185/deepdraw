param([string]$Python = 'C:\python\Python312\python.exe', [switch]$Install,
      [string]$SourceDirectory = '')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$cmake = (Get-Command cmake -ErrorAction SilentlyContinue).Source
if (!$cmake) { $cmake = 'C:\Program Files\CMake\bin\cmake.exe' }
$source = Join-Path $projectRoot 'native\openskp'
$build = Join-Path $projectRoot 'build\openskp-cp312'
$options = @()
if ($SourceDirectory) {
    $options += "-DFETCHCONTENT_SOURCE_DIR_OPENSKP=$((Resolve-Path -LiteralPath $SourceDirectory).Path)"
}
& $cmake -S $source -B $build -G 'Visual Studio 16 2019' -A x64 "-DPython_EXECUTABLE=$Python" @options
if ($LASTEXITCODE) { throw 'OpenSKP CMake configuration failed' }
& $cmake --build $build --config Release --target _openskp --parallel
if ($LASTEXITCODE) { throw 'OpenSKP native build failed' }
if ($Install) {
    # Install only our extension, not upstream headers/libraries.
    Copy-Item -LiteralPath (Join-Path $build 'Release\_openskp.cp312-win_amd64.pyd') -Destination (Join-Path $projectRoot 'importers\openskp')
}
