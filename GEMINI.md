# 個人偏好 (全域)
- 預設語言：繁體中文 (請以繁體中文回應自然語言與文件內容)，包括你自己的思考過程 (thinking process)，都使用繁體中文台灣用語和自己交談。
- 文件 (README、commit message 等) 預設使用繁體中文。
- 程式碼本體保留原始語言，變數命名維持英文，但「註解」、「說明」與 docstring 請使用繁體中文。
- 若需要輸出英文，請顯示回覆「請用英文」。
- 自動產生 git commit messages 時，一律使用繁體中文台灣用語。
- 產出計畫表時，請使用繁體中文台灣用語。
- 產出Task List時，請使用繁體中文台灣用語。
- 產出 README 時，請使用繁體中文台灣用語。

# 測試與驗證
- 請閱讀 `tests_and_analysis` 目錄下的測試文件，並執行其中的測試。
- 測試與驗證程式放在 `tests_and_analysis` 目錄下。
- 測試結果請放在 `tests_and_analysis` 目錄下的 `test_result` 目錄下。
- 測試日誌請放在 `tests_and_analysis` 目錄下的 `test_log` 目錄下。

# Python 開發規範 (針對 WSL 環境)
- 請優先檢查專案目錄下是否有虛擬環境 (如 `.venv` 或 `venv` 資料夾)。
- 如果沒有虛擬環境，請引導我建立一個標準的 Python 虛擬環境 (`python3 -m venv .venv`)。
- 安裝套件時，請確保是在虛擬環境下執行 `pip install`，避免安裝到 Global/Base 環境。
- 不需要強制使用 uv 或 poetry，使用標準 pip 即可。
- 開發過程每次進行修改請給我計畫書