@echo off
echo =======================================
echo     AUTOMATIC GITHUB UPLOADER
echo =======================================
:: Check if Git is initialized, if not, initialize it
if not exist .git (
    echo [1/4] Initializing Git repository...
    git init
    git branch -M main
    
    set /p REPO_URL="https://github.com/pophassan525/Mangament.git"
    git remote add origin %REPO_URL%
) else (
    echo [1/4] Git already initialized.
)
echo [2/4] Adding all files...
git add .
echo [3/4] Saving your changes...
git commit -m "Automated update"
echo [4/4] Sending files to GitHub...
git push -u origin main
echo =======================================
echo        UPLOAD COMPLETE!
echo =======================================
pause