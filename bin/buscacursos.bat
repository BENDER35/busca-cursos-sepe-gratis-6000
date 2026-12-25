@echo off
rem Lanzador de BuscaCursos SEPE para Windows (Python, Java o .NET)
setlocal
set "DIR=%~dp0.."
set "BUSCACURSOS_RAIZ=%DIR%"
set "PYTHONPATH=%DIR%;%PYTHONPATH%"
where python >nul 2>nul
if %errorlevel%==0 (
  python -m buscacursos %*
  goto :fin
)
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 -m buscacursos %*
  goto :fin
)
if exist "%DIR%\dist\buscacursos-cli-win-x64.exe" (
  "%DIR%\dist\buscacursos-cli-win-x64.exe" %*
  goto :fin
)
if exist "%DIR%\apps\java\target\buscacursos-java.jar" (
  java -Dbuscacursos.raiz="%DIR%" -jar "%DIR%\apps\java\target\buscacursos-java.jar" %*
  goto :fin
)
echo BuscaCursos requiere Python 3.9+, .NET 10 o Java 17+.
exit /b 1
:fin
