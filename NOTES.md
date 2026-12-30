# 《全香港巴士實時到站 ETA》v13.0 大更新 NOTES（2026-12-30）

以倉庫 HEAD（未出街 v12.1）為起點實作，逐項完成用戶 12:25–12:34 嘅 12 項清單。

## 改動檔案
- `index.html` — 全部前端功能；app 內版本字串升 **v13.0**。
- `fares.json`（新）— 運輸署官方車費/journeyTime 精簡表（111 KB，2,174 條），app 啟動時同源載入，唔使運行時下載 77 MB 原始檔。
- `tools/build_fares.py`（新）— fares.json 生成 script，可重現：`python3 tools/build_fares.py`（會下載 JSON_BUS.json 再抽取；key 格式 `營辦商|路線|正規化起點|正規化終點` → `[全程車費, 全程分鐘]`；正規化去空格＋去尾「巴士總站/總站」；優先 serviceMode R + specialType 0；雙方向各一條）。
- `.github/workflows/com.yautin.hkbuseta_v2.yml` — versionName 改 `13.0.{ver_code}`；生成嘅 MainActivity/manifest 改全屏＋新返回掣（見第 8/10 項）；打包 assets 加入 fares.json。**簽署部分冇郁**（金鑰安全另有專線接手）。

## 逐項實作
1. **附近車站**：首頁「附近車站」全屏頁——九巴＋城巴站表按 ≤60 米＋正規化站名合併，按距離排序（≤1.5 公里、上限 15 個），展開逐線即時 ETA。
2. **點對點**：改做 app 內直達線搜尋——起訖點自動完成（站名＋路線起訖點）、「目前位置」起點、按站序配對直達線，結果顯示上/落車站、站數、預計分鐘（官方全程時間按站距比例，冇官方數就站數×2.2 並標「約」）、首選路線下一班 ETA；Google Maps 留做轉乘後備。**修咗一個配對 bug**：站名配對改「精確同名＋包含」聯集，否則「屯門市中心」漏咗「屯門市中心總站」、52X 呢類線配唔到。
3. **聯營線合併**：九巴/城巴同號線合併一卡（漸變徽章「九巴/城巴」）；詳情頁同站雙邊查 ETA 合併排序、逐行標營辦商；城巴回空 eta＋「九巴時段」備註時顯示備註行，唔當冇車。車費查 KMB+CTB 行（103 = $12.9）。
4. **天氣**：全面改用天文台 API——rhrread 實時＋warnsum 警告＋fnd 九天預報（氣溫/雨量級別/濕度），首頁迷你天氣丸仔同天氣預報頁同步轉源（唔再用 open-meteo）。
5. **車費**：fares.json 查表填入各營辦商路線卡＋詳情頁。港鐵巴士寫死 $4.9 已刪（506 官方 $5.1）；城巴/嶼巴補返車費；九巴/龍運/聯營一併用官方表。查唔到就唔顯示（唔作數）。
6. **客量**：唔做——四個營辦商 ETA API 都冇客量欄位，冇作任何數字。
7. **自訂鍵盤**：搜尋框改 readonly＋inputmode=none，㩒框彈 app 內鍵盤（字母 A B C D E F H K / M N P R S T W X、數字、RESET、⌫、收起），唔彈系統鍵盤；入路線詳情自動收起。
8. **全屏**：workflow 生成嘅 MainActivity 改沉浸式——API 30+ 用 WindowInsetsController 隱藏狀態列＋導航列（transient by swipe），舊機用 FLAG_FULLSCREEN＋immersive-sticky；唔再淨係染色。
9. **實時路況**：路況頁改真數據——運輸署行車時間顯示器 v2（`https://resource.data.one.gov.hk/td/jss/Journeytimev2.xml`，主要幹道/隧道實時分鐘＋暢通/一般/繁忙色級）＋特別交通消息 XML 列表。文案只有「實時路況」，冇「預測」字眼。
10. **返回掣**：照預算王已驗證修法——MainActivity 將原有 JS 橋邏輯抽成 `handleBack()`，onCreate 註冊 `OnBackInvokedCallback`（API 33+），`onBackPressed()` 留做後備；manifest 加 `android:enableOnBackInvokedCallback="true"`。
11. **收藏＋到站提示**：收藏頁開住嗰陣每 30 秒自動刷新 ETA（收藏站顯示下一班；收藏線顯示最近站下一班，上限 10 站/6 線）。到站提示第一期：詳情頁展開站可設 5/3/0 分鐘提示（localStorage `hkbus_eta_reminders_v1`），app 開住每 20 秒檢查（聯營線雙邊取最早），到時彈橫額＋提示音＋震動；冇加背景 service／POST_NOTIFICATIONS。
12. **預計行車時間**：詳情頁頂顯示「全程官方行車時間約 X 分鐘（運輸署資料）」；逐站按站間距離比例攤分官方 journeyTime，顯示「車程：X 分鐘 · 預計 HH:MM」，頁面標明「逐站時間為估算，僅供參考」。

## 額外修正（查證發現）
- 城巴 v2 API **冇全站表端點**（`/v2/transport/citybus/stop` 回 422）——舊版嗰個 fetch 一直攞唔到城巴站名。改為逐站攞詳情 `stop/{id}`（`fetchCtbStopInfo`，有 cache），詳情頁/聯營配對/收藏都用佢。

## 驗證（無頭 Puppeteer＋真數據 fixtures 攔截；沙盒 Chrome 出唔到外網所以用 curl 預先攞真回應餵入，ETA 時間合成即時值）
- 路線載入 2,408 條；506 車費 $5.1 ✓；103 合併一卡/方向、徽章、$12.9 ✓；103 詳情雙邊 ETA 合併＋營辦商標示、官方 68 分鐘＋估算標示、逐站車程行 ✓；自訂鍵盤彈出＋輸入 ✓；附近站 15 個＋展開逐線 ETA ✓；路況頁真 JTI 行＋中文路段名＋暢通色級 ✓；天氣頁天文台 19°C＋九天 ✓；點對點 屯門市中心→旺角 出 260B/60X/52X 連估算時間＋下一班 ✓；收藏 960 顯示最近站 ETA ✓；到站提示可設定/取消並寫入 localStorage ✓。截圖存 /tmp/bus-shots（01–08）。
- workflow 內嵌 Python 生成碼 compile＋實際行一次：MainActivity 有 OnBackInvokedCallback＋immersive、manifest 有 enableOnBackInvokedCallback、assets 含 fares.json；生成嘅 MainActivity.java 用 android.jar（API 37）javac 編譯通過。
- 未驗（要真機）：全屏沉浸效果、返回掣三步行為、到站提示響聲/震動、定位實測距離、城巴逐站攞名嘅載入速度。

## 待辦銜接
- 簽署安全專線：今次 push 之後接手（Secrets 化＋刪倉庫金鑰＋重寫歷史）。
- 唔好上 Play：等用戶真機試完拍板，先用呢個 build 取代 v68 正式版草稿送審。

## 推送/CI 記錄（2026-12-30）
- 已推送 commits（main）：`b74e9fe` tools/build_fares.py、`625a7f3` fares.json、`14229a9` NOTES.md、`6729f7a` index.html（v13.0 前端全套）。
- **workflow 檔推送被 GitHub App 權限擋**：`.github/workflows/` 冇 Workflows 權限，create_or_update_file 同 push_files 都回 403。workflow 改動（全屏/返回掣/versionName 13.0/fares 打包）已喺本機 workflow 檔備妥，要用有 Workflows 權限嘅方式推（用戶本人 git push 或網頁貼上）。推之前 CI 會用舊 workflow：殼冇全屏/新返回掣、versionName 係舊格式、APK 唔包 fares.json（app 會自動隱藏車費，唔會壞）。
- CI run #39（head 6729f7a，舊 workflow）結果見主對話回報。
- 本機驗證 APK：用新 workflow 嘅生成碼＋本機 aapt2/d8/apksigner 同 repo keystore 砌出 `hk-bus-eta-13.0.75-test.apk`（vc75/13.0.75），badging/簽署（同上載金鑰一致）/dex（OnBackInvokedCallback＋immersive）/assets（fares.json）全驗過，喺 `~/workspace/your_files/hk-bus-eta/`，畀用戶真機試裝用。
