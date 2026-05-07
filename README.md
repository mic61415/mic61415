# E-Porter 傳送系統延遲監測

本專案是一個可本地部署的 E-Porter 延遲監測網頁，使用 Playwright 以「虛擬點擊」方式登入網站，並每 3 分鐘自動刷新任務狀態。主畫面只顯示延遲相關訊息，且可點擊切換「未分派」、「已分派」、「執行中」。

## 延遲規則

| 狀態 | 規則 | 程式判斷 |
| --- | --- | --- |
| 未分派 | 任務時間不得延遲超過 10 分鐘 | 任務時間 + 10 分鐘後顯示警示 |
| 已分派 | 任務時間 + 10 分鐘後不得超過 30 分鐘 | 任務時間 + 40 分鐘後顯示警示 |
| 執行中 | 任務時間 + 20 分鐘後不得超過 1 小時 | 任務時間 + 80 分鐘後顯示警示 |

## 安裝

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## 設定帳號密碼

請用環境變數保存帳號密碼，避免把密碼寫進程式碼：

```bash
export EPORTER_USERNAME="840616"
export EPORTER_PASSWORD="請填入密碼"
```

> 若登入頁欄位名稱與預設不同，可用 `EPORTER_USERNAME_SELECTOR`、`EPORTER_PASSWORD_SELECTOR`、`EPORTER_LOGIN_BUTTON_SELECTOR` 調整 CSS selector。

## 啟動

```bash
uvicorn eporter_monitor.app:app --host 127.0.0.1 --port 8000
```

開啟 <http://127.0.0.1:8000>。第一次使用請點「啟用警示通知」，瀏覽器才會允許跳出系統通知。若沒有通知權限，程式會改用瀏覽器警示視窗。

## 測試畫面（不連真實網站）

```bash
EPORTER_DEMO_MODE=true uvicorn eporter_monitor.app:app --host 127.0.0.1 --port 8000
```

## 注意事項

- 預設每 180 秒刷新一次，可用 `EPORTER_REFRESH_SECONDS` 調整。
- 此網站若需要院內網路或 VPN，請在可連線的電腦上部署。
- 若網站 HTML 欄位與預設解析不同，請提供任務列表畫面截圖或 HTML 範例，便可調整解析規則。
