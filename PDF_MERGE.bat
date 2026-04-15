@echo off
title PDF Vertical Merger
color 0f

echo =========================================
echo       [ Running PDF Merger ]
echo =========================================
echo.
echo Processing input.pdf to output.pdf...
echo.

cd /d "%~dp0"
python merge_pdf.py

echo.
echo =========================================
echo Done! Please check output.pdf.
echo Press any key to exit...
pause > nul
