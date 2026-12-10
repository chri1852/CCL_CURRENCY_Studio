$ErrorActionPreference='Stop'
$project=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$game=[IO.Path]::GetFullPath((Join-Path $project '../..'))
$run=Join-Path $project ('Diagnostics/AdaptiveBlueprints/'+(Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force "$run/Legacy","$run/Json"|Out-Null
Copy-Item -LiteralPath $PSCommandPath -Destination $run
foreach($name in 'BP_MoneyPile','BP_CoinPile','BP_MoneyPackPile','BP_Dryer'){
 & "$project/Tools/Bin/retoc.exe" to-legacy "$game/Content/Paks" "$run/Legacy" --filter "$name.uasset" --version UE5_4 2>&1|Out-File "$run/$name.log"
 if($LASTEXITCODE){throw 'Native extraction failed'}
}
$libs="$game/ModdingWork/ModularCashLine/Tools/Libraries"
foreach($name in 'Newtonsoft.Json.dll','ZstdSharp.dll','UAssetAPI.dll'){[Reflection.Assembly]::LoadFrom("$libs/$name")|Out-Null}
$mapping=[UAssetAPI.Unversioned.Usmap]::new("$game/ModdingWork/ModularCashLine/Reference/Mappings.usmap")
foreach($file in Get-ChildItem "$run/Legacy" -Recurse -Filter '*.uasset'){
 $a=[UAssetAPI.UAsset]::new($file.FullName,[UAssetAPI.UnrealTypes.EngineVersion]::VER_UE5_4,$mapping)
 [IO.File]::WriteAllText("$run/Json/$($file.BaseName).json",$a.SerializeJson())
}
$run|Set-Content "$project/Diagnostics/latest-adaptive-blueprints.txt"
Write-Output $run
