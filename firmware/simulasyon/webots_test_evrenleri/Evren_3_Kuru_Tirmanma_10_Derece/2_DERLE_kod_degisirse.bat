@echo off
rem Bu evrenin iki programini derler. Kodu degistirmediysen calistirman gerekmez.
cd /d "%~dp0controllers"
set "WEBOTS_HOME=D:/Webots"
set "PATH=D:\Webots\msys64\ucrt64\bin;D:\Webots\msys64\ucrt64\bin\cpp;D:\Webots\msys64\usr\bin;%PATH%"
set "AYAR=-std=c++17 -O2 -Wall -Wextra -D_USE_MATH_DEFINES -D_GLIBCXX_USE_CXX11_ABI=1 -I."
set "KUTUPHANE=-L%WEBOTS_HOME%/lib/controller -lCppController -lController"
set "BASLIK=-I%WEBOTS_HOME%/include/controller/cpp -I%WEBOTS_HOME%/include/controller/c"
cd ges_beyin
g++ %AYAR% %BASLIK% ges_beyin.cpp baglanti_webots.cpp beyin/beyin.cpp %KUTUPHANE% -o ges_beyin.exe
if not "%errorlevel%"=="0" goto hata
cd ..\ges_gozlemci
g++ %AYAR% %BASLIK% ges_gozlemci.cpp %KUTUPHANE% -o ges_gozlemci.exe
if not "%errorlevel%"=="0" goto hata
echo TAMAM: iki program da derlendi.
if not defined GES_BEKLEME pause
exit /b 0
:hata
echo DERLEME HATASI: yukarida "error" yazan satira bak. Webots aciksa once kapat.
if not defined GES_BEKLEME pause
exit /b 1
