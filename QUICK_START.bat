@echo off
echo ============================================
echo FrameFix - Quick Build Script
echo ============================================
echo.

echo Step 1: Checking device connection...
adb devices
echo.

echo Step 2: Opening project in Android Studio...
echo.
echo Please:
echo 1. Open Android Studio
echo 2. File -^> Open -^> Select: %CD%\android
echo 3. Wait for Gradle sync
echo 4. Click Run button (green play icon)
echo 5. Select your Samsung S23 Ultra
echo.

pause

echo.
echo ============================================
echo ALTERNATIVE: Direct ADB Install
echo ============================================
echo.
echo If you already have a built APK:
echo   adb install -r app\build\outputs\apk\debug\app-debug.apk
echo.

pause

