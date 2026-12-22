#define AppName "WinPhotoCalendar"
#define AppExe AppName + ".exe"
#define AppVersion GetStringFileInfo("..\dist\" + AppExe, "ProductVersion")
#if AppVersion == ""
  #error "Versione della portable mancante"
#endif

[Setup]
AppId=ThemedPhotoCalendar
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=RS ecosystem
VersionInfoVersion={#AppVersion}
VersionInfoProductVersion={#AppVersion}
VersionInfoProductTextVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
MinVersion=10.0
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#AppExe}
OutputDir=..\build\setup
OutputBaseFilename={#AppName}-Setup-{#AppVersion}
SetupIconFile=..\build\calendar.ico
WizardStyle=modern
Compression=zip
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "desktopicon"; Description: "Crea un collegamento sul desktop"; Flags: unchecked

[InstallDelete]
Type: files; Name: "{userprograms}\Themed Photo Calendar.lnk"; Check: LegacyInstall
Type: files; Name: "{userdesktop}\Themed Photo Calendar.lnk"; Check: LegacyInstall
Type: files; Name: "{app}\ThemedPhotoCalendar.exe"; Check: LegacyInstall

[Files]
Source: "..\dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\docs\GUIDA.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Avvia {#AppName}"; Flags: nowait postinstall skipifsilent

[Code]
function LegacyInstall: Boolean;
var
  OldIcon: String;
begin
  Result := RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Uninstall\ThemedPhotoCalendar_is1',
    'DisplayIcon', OldIcon) and (CompareText(OldIcon, ExpandConstant('{app}\ThemedPhotoCalendar.exe')) = 0);
end;
