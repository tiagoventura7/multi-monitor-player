; Multi-Monitor Player — Windows installer (Inno Setup 6), built by .github/workflows/build.yml from the same files as the
; portable zip. Defines given by the workflow: AppVer (e.g. "Beta V0.69"), Build (e.g. "5.38.267"), SrcDir (the PyInstaller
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
Name: "{autoprograms}\Multi-Monitor Player (Classic Tk)"; Filename: "{app}\Multi-Monitor Player.exe"; Parameters: "--classic"

[Run]
Filename: "{app}\Multi-Monitor Player.exe"; Description: "{cm:LaunchProgram,Multi-Monitor Player}"; Flags: nowait postinstall skipifsilent runasoriginaluser

[UninstallDelete]
; (files an in-app update added, and the update's leftovers; the user's data in other folders: see [Code], they are asked)
Type: filesandordirs; Name: "{app}"

[CustomMessages]
pt.AskDelData=Apagar também os dados guardados pela Multi-Monitor Player noutras pastas do sistema?%n%n%1%nIsto inclui as definições, a cache (miniaturas, YouTube), os logs, as contas e sessões guardadas e as ferramentas que a app transferiu.%n%nEscolha «Não» se for voltar a instalar e quiser manter as definições.
en.AskDelData=Also delete the data Multi-Monitor Player saved in other folders of this computer?%n%n%1%nThis includes the settings, the cache (thumbnails, YouTube), the logs, saved accounts and sessions, and the tools the app downloaded.%n%nChoose «No» if you will install it again and want to keep the settings.

[Code]
function UserDataPaths(): TArrayOfString;
var H: String;
begin
  H := GetEnv('USERPROFILE');
  SetArrayLength(Result, 7);
  Result[0] := ExpandConstant('{localappdata}\Multi-Monitor Player');
  Result[1] := H + '\.leitor_multimonitor.json';
  Result[2] := H + '\.leitor_youtube_cookies.txt';
  Result[3] := H + '\.leitor_accounts';
  Result[4] := H + '\.leitor_sync';
  Result[5] := H + '\.leitor_spotify_browser';
  Result[6] := H + '\.leitor_multimonitor.json.bak';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var RC, I: Integer; P: TArrayOfString; L: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    { while the program is still there: this user's virtual cameras / microphones, then the firewall rule }
    Exec(ExpandConstant('{app}\Multi-Monitor Player.exe'), '--mmp-uninstall-cleanup', '', SW_HIDE, ewWaitUntilTerminated, RC);
    Exec(ExpandConstant('{sys}\netsh.exe'), 'advfirewall firewall delete rule name="MMP Player UDP"', '', SW_HIDE, ewWaitUntilTerminated, RC);
  end;
  if CurUninstallStep = usPostUninstall then
  begin
    P := UserDataPaths();
    L := '';
    for I := 0 to GetArrayLength(P) - 1 do
      if DirExists(P[I]) or FileExists(P[I]) then
        L := L + '  • ' + P[I] + #13#10;
    if (L <> '') and not UninstallSilent then
      if MsgBox(FmtMessage(CustomMessage('AskDelData'), [L]), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        for I := 0 to GetArrayLength(P) - 1 do
        begin
          if DirExists(P[I]) then DelTree(P[I], True, True, True)
          else if FileExists(P[I]) then DeleteFile(P[I]);
        end;
  end;
end;
