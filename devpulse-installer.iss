; Inno Setup script for DevPulse
; Compile with: iscc installer.iss
; Requires: Inno Setup 6+ (https://jrsoftware.org/isinfo.php)

#define MyAppName "DevPulse"
#define MyAppPublisher "AaronKibysz"
#define MyAppURL "https://github.com/AaronKibysz/DEVPulse"
#define MyAppExeName "DevPulse.exe"
#define MyAppVersion "0.1.0"

[Setup]
AppId={{{{BEEF0000-0000-0000-0000-000000000001}}}}
AppName={#MyAppName}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
Version={#MyAppVersion}
UsePreviousAppVersion=yes
LicenseFile=LICENSE
Directory={code:GetInstallDir}
GroupName={#MyAppName}
AllowNoIcons=yes
AllowRootDirectory=yes
RootDirectory=yes
PrivilegesRequired=lowest
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "quicklaunchicon"; Description: "{cm:CreateQuickLaunchIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\DevPulse\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallProgram,#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, "&", "&&")}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"

[Code]
function GetInstallDir(Value: string): string;
var
  InstallDir: string;
begin
  if IsAdminInstallMode() then
    InstallDir := ExpandConstant("{localappdata}\Programs\{#MyAppName}")
  else
    InstallDir := ExpandConstant("{userappdata}\{#MyAppName}");
  Result := InstallDir;
end;
