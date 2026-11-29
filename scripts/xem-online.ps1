# =====================================================================
#  Xem thử web Giáo xứ Bến Hải qua link online tạm (Cloudflare Tunnel)
#
#  Cách chạy (PowerShell, đứng ở thư mục dự án):
#     powershell -ExecutionPolicy Bypass -File scripts\xem-online.ps1
#
#  CHỈ ĐỂ XEM THỬ: link tạm, đổi mỗi lần chạy, tắt máy là mất.
#  Không nhập dữ liệu thật của thiếu nhi khi đang mở link công khai.
#  Dừng: bấm Ctrl+C trong cửa sổ này.
# =====================================================================

$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)
$Port = 5000

function Buoc($text) { Write-Host ""; Write-Host "==> $text" -ForegroundColor Cyan }
function Loi($text)  { Write-Host ""; Write-Host "LỖI: $text" -ForegroundColor Red; Read-Host "Bấm Enter để thoát"; exit 1 }

# Trả về đường dẫn python.exe nếu chạy được và là Python 3.10+, ngược lại trả về $null
function Test-Python($Exe, $Extra) {
    try {
        $Out = & $Exe @Extra -c "import sys; print(sys.executable) if sys.version_info >= (3, 10) else sys.exit(1)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $Out) { return ($Out | Select-Object -Last 1).ToString().Trim() }
    } catch {}
    return $null
}

# Tìm Python thật. Bỏ qua "lối tắt" Microsoft Store trong thư mục WindowsApps
# (lối tắt này chỉ in thông báo mở Store, không phải Python).
function Find-Python {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $P = Test-Python "py" @("-3"); if ($P) { return $P }
    }
    foreach ($C in (Get-Command python -All -ErrorAction SilentlyContinue)) {
        if ($C.Source -like "*\WindowsApps\*") { continue }
        $P = Test-Python $C.Source @(); if ($P) { return $P }
    }
    foreach ($G in @("$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe", "$env:ProgramFiles\Python3*\python.exe")) {
        foreach ($F in (Get-ChildItem $G -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
            $P = Test-Python $F.FullName @(); if ($P) { return $P }
        }
    }
    return $null
}

function Nap-Lai-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

# 1. Kiểm tra Python (tự cài nếu chưa có)
Buoc "Kiểm tra Python"
$PyBase = Find-Python
if (-not $PyBase) {
    Write-Host "Chưa có Python (lệnh 'python' hiện chỉ là lối tắt Microsoft Store). Đang cài Python 3.13 bằng winget..." -ForegroundColor Yellow
    winget install --id Python.Python.3.13 -e --scope user --accept-source-agreements --accept-package-agreements
    Nap-Lai-Path
    $PyBase = Find-Python
    if (-not $PyBase) {
        Loi "Chưa tìm thấy Python sau khi cài. Đóng PowerShell, mở cửa sổ mới rồi chạy lại script. Nếu vẫn lỗi: cài Python 3.13 từ python.org (tick 'Add python.exe to PATH')."
    }
}
Write-Host "Dùng Python: $PyBase"
& $PyBase --version

# 2. Cài cloudflared nếu chưa có
Buoc "Kiểm tra cloudflared"
if (-not (Get-Command cloudflared -ErrorAction SilentlyContinue)) {
    Write-Host "Chưa có cloudflared, đang cài bằng winget..."
    winget install --id Cloudflare.cloudflared -e --accept-source-agreements --accept-package-agreements
    Nap-Lai-Path  # để dùng được ngay trong cửa sổ này
    if (-not (Get-Command cloudflared -ErrorAction SilentlyContinue)) {
        Loi "Cài cloudflared xong nhưng chưa nhận. Đóng PowerShell, mở cửa sổ mới rồi chạy lại script."
    }
}
cloudflared --version

# 3. Môi trường Python + thư viện
Buoc "Chuẩn bị môi trường Python (.venv)"
# Xóa .venv hỏng (thư mục có nhưng thiếu python.exe) từ lần chạy lỗi trước
if ((Test-Path ".venv") -and -not (Test-Path ".venv\Scripts\python.exe")) { Remove-Item ".venv" -Recurse -Force }
if (-not (Test-Path ".venv\Scripts\python.exe")) { & $PyBase -m venv .venv }
if (-not (Test-Path ".venv\Scripts\python.exe")) { Loi "Không tạo được môi trường .venv (xem thông báo phía trên)." }
$Py = (Resolve-Path ".venv\Scripts\python.exe").Path
& $Py -m pip install -q --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) { Loi "Cài thư viện không thành công (xem thông báo phía trên)." }

# 4. Database
Buoc "Chuẩn bị database"
& $Py -m flask --app app init-db
$CoGioLe = & $Py -c "from app import create_app; from app.models import GioLeThuong; a = create_app(); a.app_context().push(); print(1 if GioLeThuong.query.first() else 0)"
if ($CoGioLe -eq "0") { & $Py -m flask --app app seed-gio-le }
$CoAdmin = & $Py -c "from app import create_app; from app.models import User; a = create_app(); a.app_context().push(); print(1 if User.query.filter_by(role='admin').first() else 0)"
if ($CoAdmin -eq "0") {
    Write-Host "Chưa có tài khoản admin. Tạo ngay (mật khẩu tối thiểu 8 ký tự, nên đặt mật khẩu mạnh):" -ForegroundColor Yellow
    & $Py -m flask --app app create-admin
}

# 5. Chạy web: TẮT debug (trang lỗi debug cho phép chạy lệnh trên máy) + SECRET_KEY ngẫu nhiên
Buoc "Khởi động web ở cổng $Port"
$Bytes = New-Object byte[] 32
[Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($Bytes)
$env:SECRET_KEY = ([BitConverter]::ToString($Bytes) -replace "-", "")
$env:FLASK_DEBUG = "0"
$Web = Start-Process -FilePath $Py -ArgumentList "-m", "flask", "--app", "app", "run", "--port", "$Port", "--no-debugger", "--no-reload" -PassThru -WindowStyle Minimized

$SanSang = $false
for ($i = 0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    try { Invoke-WebRequest "http://127.0.0.1:$Port/" -UseBasicParsing -TimeoutSec 2 | Out-Null; $SanSang = $true; break } catch {}
}
if (-not $SanSang) { Stop-Process -Id $Web.Id -ErrorAction SilentlyContinue; Loi "Web không khởi động được. Có thể cổng $Port đang bị chương trình khác dùng." }
Write-Host "Web đang chạy: http://127.0.0.1:$Port" -ForegroundColor Green

# 6. Tạo link online
Buoc "Tạo link online (tìm dòng có https://....trycloudflare.com bên dưới)"
Write-Host "Gửi link đó cho người cần xem. Bấm Ctrl+C để dừng." -ForegroundColor Yellow
try {
    cloudflared tunnel --no-autoupdate --url "http://localhost:$Port"
} finally {
    Stop-Process -Id $Web.Id -ErrorAction SilentlyContinue
    Write-Host "Đã tắt web và link online."
}
