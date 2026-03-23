REM /scripts/run_tests.bat
REM Run all unit tests and integration tests. 

@echo off
echo Running all tests...

REM Add the project root directory to the PYTHONPATH so that pytest can correctly locate the app module
set "PYTHONPATH=..;%PYTHONPATH%"

REM Call pytest
REM -v: verbose, displays detailed information
REM -s: shows the print statements in the test functions in the output
pytest ../tests -v -s

echo Test run finished.
pause
