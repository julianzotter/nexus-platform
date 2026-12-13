@echo off
setlocal
pushd "%~dp0" || exit /b 1
if /I "%~1"=="test" goto test
if /I "%~1"=="sync" goto sync
if /I "%~1"=="pr" goto pr
if /I "%~1"=="verify" goto verify
echo registry.cmd test / verify / sync / pr owner/repo nexus-registry-branch
popd
exit /b 2
:test
python -B -m unittest discover -s tests -v
goto end
:verify
python -B -m nexus_source.ssot --db private/ssot.sqlite verify
goto end
:sync
python -B -m nexus_source.maintenance private/sync.json
goto end
:pr
python -B -m unittest discover -s tests -v
if errorlevel 1 goto end
python -B -m nexus_source.publish --execute github "%~2" "%~3" --pr
:end
set result=%errorlevel%
popd
exit /b %result%
