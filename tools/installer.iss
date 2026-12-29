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
DisableProgramGroupPage=yes
DisableReadyPage=yes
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
Name: desktop; Description: "Put Chess War on the desktop"

[Files]
Source: "{#Game}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Licenses}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Chess War"; Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"
Name: "{autodesktop}\Chess War"; Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"; Tasks: desktop

[Run]
Filename: "{app}\ChessWar.exe"; Parameters: "{#Arguments}"; WorkingDir: "{app}"; Description: "Play Chess War now"; Flags: nowait postinstall skipifsilent
