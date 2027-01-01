[Setup]
AppId={{2A7501AF-4211-400B-9DB0-722DB6BA07E3}
AppName=Chess War
AppVersion={#Version}
AppVerName=Chess War {#Version}
VersionInfoVersion={#Version}
DefaultDirName={autopf}\Chess War
PrivilegesRequired=lowest
MinVersion=10.0
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableWelcomePage=yes
DisableDirPage=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
UsePreviousAppDir=no
UsePreviousTasks=no
ShowLanguageDialog=no
WizardStyle=modern dark
SetupIconFile={#Pictures}\icon.ico
WizardImageFile={#Pictures}\large.png
WizardSmallImageFile={#Pictures}\small.png
UninstallDisplayName=Chess War
UninstallDisplayIcon={app}\ChessWar.exe
Compression=zip/9
SolidCompression=no
OutputDir={#Target}
OutputBaseFilename={#Name}

[Tasks]
Name: desktop; Description: "Put Chess War on the desktop"; Check: IsNewInstall

[Files]
Source: "{#Game}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Licenses}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Chess War"; Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"
Name: "{autodesktop}\Chess War"; Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"; Tasks: desktop; Check: IsNewInstall
Name: "{autodesktop}\Chess War"; Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"; Check: ShouldUpdateDesktopShortcut

[Run]
Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"; Description: "Play Chess War now"; Flags: nowait postinstall skipifsilent

[Code]
const
  UninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{2A7501AF-4211-400B-9DB0-722DB6BA07E3}_is1';
  NewVersion = '{#Version}';

var
  InstallMode: String;
  InstalledDir: String;
  OldVersion: String;
  OldVersionValid: Boolean;
  HasDesktopShortcut: Boolean;
  StatusPageID: Integer;

function IsNewInstall: Boolean;
begin
  Result := InstallMode = 'new';
end;

function ShouldUpdateDesktopShortcut: Boolean;
begin
  Result := (InstallMode <> 'new') and HasDesktopShortcut;
end;

function InitializeSetup: Boolean;
var
  Location: String;
  OldPacked, NewPacked: Int64;
  Cmp: Integer;
begin
  InstallMode := 'new';
  InstalledDir := '';
  OldVersion := '';
  OldVersionValid := False;
  HasDesktopShortcut := False;
  StatusPageID := -1;

  if RegQueryStringValue(HKEY_CURRENT_USER, UninstallKey, 'InstallLocation', Location) then
  begin
    Location := RemoveBackslashUnlessRoot(Trim(Location));
    if (Location <> '') and FileExists(AddBackslash(Location) + 'ChessWar.exe') then
    begin
      InstalledDir := Location;
      RegQueryStringValue(HKEY_CURRENT_USER, UninstallKey, 'DisplayVersion', OldVersion);
      OldVersion := Trim(OldVersion);
      if StrToVersion(OldVersion, OldPacked) and StrToVersion(NewVersion, NewPacked) then
      begin
        OldVersionValid := True;
        Cmp := ComparePackedVersion(OldPacked, NewPacked);
        if Cmp < 0 then
        begin
          InstallMode := 'update';
          Log('Chess War: update from ' + OldVersion);
        end
        else if Cmp = 0 then
        begin
          InstallMode := 'repair';
          Log('Chess War: repair');
        end
        else
        begin
          InstallMode := 'newer';
          Log('Chess War: newer ' + OldVersion + ' found');
          SuppressibleMsgBox('A newer Chess War (' + OldVersion + ') is on this PC. Nothing has been changed.', mbError, MB_OK, IDOK);
          Result := False;
          Exit;
        end;
      end
      else
      begin
        InstallMode := 'update';
        if OldVersion <> '' then
          Log('Chess War: update from ' + OldVersion)
        else
          Log('Chess War: update from unknown');
      end;
      Result := True;
      Exit;
    end;
  end;

  Log('Chess War: new');
  Result := True;
end;

procedure InitializeWizard;
var
  Page: TOutputMsgWizardPage;
  Title, Body: String;
begin
  if InstallMode = 'new' then
    Exit;

  HasDesktopShortcut := FileExists(ExpandConstant('{autodesktop}\Chess War.lnk'));
  WizardForm.DirEdit.Text := InstalledDir;

  if InstallMode = 'update' then
  begin
    Title := 'Update Chess War';
    if OldVersionValid then
      Body := 'Chess War ' + OldVersion + ' is on this PC. It will be updated to ' + NewVersion + '. Your settings and unlocked factions stay as they are.'
    else
      Body := 'An older version of Chess War is on this PC. It will be updated to ' + NewVersion + '. Your settings and unlocked factions stay as they are.';
  end
  else
  begin
    Title := 'Repair Chess War';
    Body := 'Chess War ' + NewVersion + ' is already on this PC. It will be installed again, in case a file is broken.';
  end;

  Page := CreateOutputMsgPage(wpWelcome, Title, 'Chess War ' + NewVersion, Body);
  StatusPageID := Page.ID;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := False;
  if InstallMode <> 'new' then
  begin
    if (PageID = wpSelectDir) or (PageID = wpSelectTasks) then
      Result := True;
  end;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if (StatusPageID >= 0) and (CurPageID = StatusPageID) then
  begin
    if InstallMode = 'update' then
      WizardForm.NextButton.Caption := 'Update'
    else if InstallMode = 'repair' then
      WizardForm.NextButton.Caption := 'Repair';
  end;
end;
