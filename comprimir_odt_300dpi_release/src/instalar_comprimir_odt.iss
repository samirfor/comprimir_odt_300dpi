#define MyAppName "ComprimirODT300DPI"
#define MyAppVersion "1.1.0"
#define MyAppExeName "ComprimirODT300DPI.exe"

[Setup]
AppId={{8E6B3B7F-9D4A-4A5E-8B21-7C1D0E4F9A12}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer_out
OutputBaseFilename=Setup_ComprimirODT300DPI
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "comprimir_odt_300dpi.json"; DestDir: "{app}"; Flags: onlyifdoesntexist

[Registry]
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPI"; ValueType: string; ValueName: ""; ValueData: "Comprimir imagens (valores padrão)"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPI"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\{#MyAppExeName}"",0"
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPI\command"; ValueType: string; ValueName: ""; ValueData: "cmd.exe /c """"{app}\{#MyAppExeName}"" ""%1"" --open --skip-first-body-image"""
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPICustom"; ValueType: string; ValueName: ""; ValueData: "Comprimir com DPI/qualidade personalizados…"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPICustom"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\{#MyAppExeName}"",0"
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\.odt\shell\ComprimirODT300DPICustom\command"; ValueType: string; ValueName: ""; ValueData: "cmd.exe /c """"{app}\{#MyAppExeName}"" ""%1"" --open --skip-first-body-image --prompt-settings"""

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
