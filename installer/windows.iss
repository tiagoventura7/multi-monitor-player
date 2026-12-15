; Multi-Monitor Player — Windows installer (Inno Setup 6), built by .github/workflows/build.yml from the same files as the
; portable zip. Defines given by the workflow: AppVer (e.g. "Beta V0.40"), Build (e.g. "5.38.238"), SrcDir (the PyInstaller
; folder), IconFile, OutDir, OutName.
; «Update app» inside the app keeps working on installed copies: it copies the new portable files over this folder (asking
; for administrator rights when the folder is in Program Files).

#ifndef AppVer
  #define AppVer "dev"
#endif
#ifndef Build
  #define Build "0.0.0"
#endif

[Setup]
AppId={{E85B84C0-940D-4B20-B162-AEB89B2F4F17}
AppName=Multi-Monitor Player
AppVersion={#AppVer} ({#Build})
AppVerName=Multi-Monitor Player {#AppVer}
VersionInfoVersion={#Build}
AppPublisher=Tiago Ventura
AppPublisherURL=https://github.com/tiagoventura7/multi-monitor-player
AppSupportURL=https://github.com/tiagoventura7/multi-monitor-player/issues
AppUpdatesURL=https://github.com/tiagoventura7/multi-monitor-player/releases
DefaultDirName={autopf}\Multi-Monitor Player
DefaultGroupName=Multi-Monitor Player
DisableProgramGroupPage=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SetupIconFile={#IconFile}
UninstallDisplayIcon={app}\Multi-Monitor Player.exe
UninstallDisplayName=Multi-Monitor Player
OutputDir={#OutDir}
OutputBaseFilename={#OutName}
; (lzma2/ultra64 ran out of memory in ISCC on GitHub's runner with ~1 GB of app files)
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMADictionarySize=65536
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
ShowLanguageDialog=auto

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SrcDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Multi-Monitor Player"; Filename: "{app}\Multi-Monitor Player.exe"
Name: "{autodesktop}\Multi-Monitor Player"; Filename: "{app}\Multi-Monitor Player.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Multi-Monitor Player.exe"; Description: "{cm:LaunchProgram,Multi-Monitor Player}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; (files an in-app update added, and the update's leftovers: the user's settings live in the user folder and stay)
Type: filesandordirs; Name: "{app}"
