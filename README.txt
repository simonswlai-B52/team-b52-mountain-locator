Team B52 Mountain Locator v1.0
==============================

A. PC 測試：以 Edge 或 Chrome 開啟 index.html（亦可使用獨立版 B52_Mountain_Locator.html）。
   不需要安裝 Python，不需要網路；地圖及 Excel 轉換資料均已內嵌。
   手機版按「山岳清單」勾選，按「地圖」查看；PC 則左右分類、中央地圖。

B. PWA 安裝：將 index.html、manifest.webmanifest、sw.js、icon-192.png、icon-512.png
   放在同一 HTTPS 網站目錄。請先確認衛星圖的使用/公開授權，以及登山足跡是否適合公開。
   iPhone：Safari 開啟該 HTTPS 網址，分享 → 加入主畫面（如有「作為網頁 App 開啟」請啟用）。
   Android：Chrome 開啟網址，選單 → 安裝應用程式/加入主畫面。
   PC：Edge/Chrome 網址列安裝按鈕或選單安裝。
   等待「離線快取已就緒」，再測試飛航模式。首次安裝需要網路，清除網站資料會移除離線快取。
   GPS 需要 HTTPS 或 localhost 及裝置位置權限；衛星圖為固定影像、非導航圖。

C. 更新資料（選用）：
   在 PC 安裝 Python 及 openpyxl（py -m pip install openpyxl）。
   py update_data.py "小百岳列表及登頂日期(20250318).xlsm" data.json
   在 App 的山岳清單底部按「匯入更新資料 JSON」，選擇 data.json。
   匯入只更新該瀏覽器/裝置的 localStorage；不會自動同步其他手機或改寫 Excel。
   需要將更新後的資料永久內嵌在公開版本時，可用 rebuild.py 重建 index.html，再更新部署。

D. 原始資料：Location A/B/E/F/G/H、到訪地點 B/C/D/E/F。
   延續 v3 經緯度範圍與度分格式，60 分正規化為下一度。
   H 欄缺值時從同名到訪紀錄 C 欄找有效標高，三汀山另以使用者確認 480 m 備援。
   500、1000、1500、2000 m 歸入較高一組。
   外島超出本島底圖者，勾選後以座標示意小圖與山名顯示，不是假造衛星圖。
   原圖底部著作權標示保留。圖像座標為原程式線性近似，不適合精準導航。
