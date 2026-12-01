# Stahne CAD modely (STEP v ZIP) soucastek CyberBrick z Bambu wiki
# a rozbali kazdy do vlastni podslozky v podklady\cad.
$ErrorActionPreference = 'Stop'
$base = 'https://wiki.bambulab.com/cyberbrick/manual/'
$root = Join-Path $PSScriptRoot '..\podklady\cad'
$files = @(
    'cad_multi-function_controller_core-xa003.zip',
    'cad_remote_control_transmitter-xa003-xa005.zip',
    'cad_remote_control_receiver-xa003-xa004.zip',
    'cad_power_switch_board_with_2pin_xh2.54_connector-xa007.zip',
    'cad_momentary_button_with_2pin_sh1.0_connector-xa008.zip',
    'cad_single-axis_channel_joystick_with_3pin_sh1.0_connector-xa009.zip',
    'cad_three-position_rocker_switch_module_with_3pin_sh1.0_connector-xa010.zip',
    'cad_dual-axis_channel_joystick_with_3pin_sh1.0_connector-xa011.zip',
    'cad_14500_7.4v_800mah_li-ion_battery-pc003.zip',
    'cad_3x1.5v_aaa_battery_case_with_xh2.54_connector-xa012.zip',
    'cad_m2.5x6_bhcs_machine_screw-_aa050.zip',
    # testovaci platforma: serva, motory a svetla
    'cad_9g_servo_motor_with_clutch_protection-pg002-pg001.zip',
    'cad_030_micro_dc_motor_with_sh1.0-la024.zip',
    'cad_ws2812_led_hub_with_3pin_sh1.0_connector-xa006.zip',
    'cad_ws2812_rgbw_led_with_0.8mm_idc-kb003.zip',
    # kolo na motoru: tistena prevodovka motoru 030 (3MF + navod), guma kola LA027
    'application_030_micro_dc_motor_with_sh1.0_la024.zip',
    'cad_%CF%8633.7%C3%9713.85mm_rubber_tire-la027.zip'
)
New-Item -ItemType Directory -Force (Join-Path $root 'zip') | Out-Null
foreach ($f in $files) {
    $zip = Join-Path $root "zip\$f"
    if (-not (Test-Path $zip)) {
        Write-Host "Stahuji $f"
        curl.exe -sSfL -o $zip ($base + $f)
        if ($LASTEXITCODE -ne 0) { throw "Stazeni selhalo: $f" }
    }
    $dir = Join-Path $root ([IO.Path]::GetFileNameWithoutExtension($f))
    Expand-Archive $zip -DestinationPath $dir -Force
}
Get-ChildItem $root -Recurse -File -Exclude *.zip | Select-Object @{n='Soubor';e={$_.FullName.Substring((Resolve-Path $root).Path.Length+1)}}, @{n='MB';e={[math]::Round($_.Length/1MB,2)}}
