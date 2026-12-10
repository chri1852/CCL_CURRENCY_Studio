param([Parameter(Mandatory=$true)][string]$Run)
$ErrorActionPreference='Stop';$case=(Resolve-Path -LiteralPath $Run).Path
$rows=@()
foreach($variant in @('baseline','exact')){
 $source=if($variant -eq 'baseline'){'baseline'}else{'array'}
 Copy-Item -LiteralPath "$case/CFPiles-$source.lua" -Destination "$case/Fixture/Binaries/Win64/ue4ss/Mods/CurrencyFramework/Scripts/CFPiles.lua" -Force
 $visuals=if($variant -eq 'baseline'){'Baseline'}else{'ExactArray'}
 & "$PSScriptRoot/Test-MeshArrayBenchmark.ps1" -ReserveFixture "$case/Fixture" -ReserveVisuals "$case/$visuals" -ReserveConfig "$case/array-config.lua" -QuestCheck -ExitVariant NoStory -GracefulExit -NoNewBanknotes -Probe mesh-array-visual-probe.lua -TimeoutSeconds 150
 $native=(Get-Content -LiteralPath "$PSScriptRoot/../Diagnostics/latest-runtime.txt").Trim()
 $exit=Get-Content -LiteralPath "$native/process-exit.json" -Raw | ConvertFrom-Json
 if(-not $exit.Clean -or $exit.ExitCode -ne 0){throw 'Visual probe did not exit cleanly'}
 $rows+=@{variant=$variant;run=$native;clean_exit=$true}
 ConvertTo-Json -InputObject @($rows) -Depth 4 | Set-Content -LiteralPath "$case/visual-index.json"
}
Copy-Item -LiteralPath $PSCommandPath -Destination $case -Force
