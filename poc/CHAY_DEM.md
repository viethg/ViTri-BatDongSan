# Chạy đêm PoC: cách xem và cách dừng

Đang chạy, tách khỏi VS Code/LLM:
- `poc/giam_sat.py`, chạy bằng pythonw, không có cửa sổ.
- Giám sát khởi động `poc/chay_dem.py` (runner kiểm khớp) và trông `src/w4/hn_nhung_cv.py` (nhúng Hà Nội).

Mọi lệnh dưới đây chạy trong PowerShell.

## Xem trạng thái

Cập nhật 5 phút một lần:

```powershell
Get-Content "C:\Users\ADMIN\Desktop\New folder\poc\trang_thai\TRANG_THAI.md"
```

Nhật ký chi tiết:

```powershell
Get-Content "C:\Users\ADMIN\Desktop\New folder\poc\trang_thai\log_chay_dem.txt" -Tail 30
Get-Content "C:\Users\ADMIN\Desktop\New folder\poc\trang_thai\log_giam_sat.txt" -Tail 20
```

Kết quả cuối (có khi runner xong): `poc/BAO_CAO_DEM.md`, `results/w4/poc/kiem_khop.csv`.

## Dừng

Dừng giám sát TRƯỚC, nếu không nó sẽ khởi động lại runner. Lệnh dưới dừng giám sát và runner, không đụng nhúng Hà Nội:

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'giam_sat\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'chay_dem\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
```

Dừng thêm nhúng Hà Nội (chỉ khi thật cần; chạy lại thì nó tự đi tiếp từ lô đã lưu):

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'hn_nhung_cv\.py' -and $_.Name -match 'python' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
```

## Chạy lại sau khi dừng

Giám sát bỏ qua bước và lô đã có dấu `.xong` trong `poc/trang_thai/`:

```powershell
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = '"C:\Users\ADMIN\miniconda3\pythonw.exe" poc\giam_sat.py'; CurrentDirectory = 'C:\Users\ADMIN\Desktop\New folder' }
```

Muốn chạy lại một bước từ đầu: xóa `poc/trang_thai/<bước>.xong` và `<bước>_lo_*.xong` của bước đó, rồi xóa `runner.hoan_tat`.

## Giao diện (dữ liệu giả, chưa dùng lõi thật)

```powershell
cd "C:\Users\ADMIN\Desktop\New folder"
C:\Users\ADMIN\miniconda3\python.exe -m streamlit run poc/app.py --server.address localhost --server.headless true --browser.gatherUsageStats false
```

Đổi sang lõi thật: sửa `NGUON = "gia"` thành `"that"` trong `poc/giao_tiep.py`. Chỉ làm sau khi kiểm khớp đã qua.
