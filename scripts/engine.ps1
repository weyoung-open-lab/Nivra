$ErrorActionPreference = 'Stop'
# Pin upstream to b13304. Use a static MSVC runtime, no TLS, web interface or remote tools.
$VS = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (!$VS) { throw 'MSVC x64 build tools required' }
Import-Module "$VS\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
Enter-VsDevShell -VsInstallPath $VS -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
cmake -S upstream -B build-engine -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded -DCMAKE_POLICY_DEFAULT_CMP0091=NEW -DBUILD_SHARED_LIBS=OFF -DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_AVX512=OFF -DGGML_OPENMP=OFF -DGGML_CCACHE=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_SUBPROCESS=OFF -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_SERVER=ON
if ($LASTEXITCODE) { throw 'Configure failed' }
cmake --build build-engine --target llama-server --parallel 4
if ($LASTEXITCODE) { throw 'Build failed' }
New-Item -ItemType Directory -Force engine | Out-Null
Copy-Item build-engine/bin/llama-server.exe engine/
Copy-Item upstream/LICENSE engine/LICENSE-llama.cpp
if (Test-Path upstream/licenses) { Copy-Item upstream/licenses engine -Recurse -Force }
$imports = dumpbin /dependents engine/llama-server.exe | Out-String
Write-Output $imports
if ($imports -match 'MSVCP\d+|VCRUNTIME\d+|VCOMP\d+|ggml.*\.dll|llama.*\.dll') { throw 'Unexpected runtime DLL' }
& engine/llama-server.exe --version
if ($LASTEXITCODE) { throw 'Cannot run engine' }
