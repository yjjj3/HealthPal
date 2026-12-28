[English](README.md) · **繁體中文**

![HealthPal 慢性病日常健康管理，整合健康追蹤、用藥提醒、飲食分析與家庭共享](docs/readme/zh-TW/cover.png)

[操作畫面](#操作畫面) · [個人貢獻](#個人貢獻) · [系統架構](#系統架構)<br>
[工程設計](#工程設計亮點) · [研究評估](#研究與評估) · [測試驗證](#測試與驗證) · [安裝](#安裝與執行)

# HealthPal

[![main 分支 CI 驗證狀態](https://github.com/yjjj3/HealthPal/actions/workflows/validate.yml/badge.svg?branch=main&event=push)](https://github.com/yjjj3/HealthPal/actions/workflows/validate.yml?query=branch%3Amain+event%3Apush)

`iOS 16+`  `Flutter`  `Firebase`  `HealthKit`  `GPT-4o`

## 專案介紹

HealthPal 是一款協助慢性病患者管理日常健康的 **iOS App**。從領藥、記錄三餐到在家量血壓，使用者可以用照片和裝置同步減少手動輸入，也能追蹤睡眠與運動、選擇與家人分享的紀錄，並在回診前匯出 PDF 報告。

## 專案成果摘要

| 驗證項目 | 成果 |
| --- | --- |
| [Ubuntu 自動化測試](#測試與驗證) | 四組測試共 **348 項通過**、1 項跳過、0 項失敗 |
| [macOS 原生建置](#測試與驗證) | 成功建置免簽署的 iOS 16+ App，確認 Widget 已嵌入 |
| [iPhone 實機驗證](#iphone-實機功能驗證) | 手動完成 **7 項流程**，包含從 OMRON 血壓計實際量測到 App 顯示 |

自動化測試與建置結果取自 [GitHub Actions #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127) · `be0db18`

## 操作畫面

![處方箋辨識、AI 餐點分析與 OMRON 血壓同步](docs/readme/zh-TW/preview.png)

查看大圖 · [處方箋](docs/readme/scan.png) · [餐點分析](docs/readme/meal.png) · [OMRON](docs/readme/pressure.png)

*畫面由 iPhone 實機截圖裁切拼排，個人資料已遮蔽。OMRON 量測結果先同步至 Apple「健康」，再由 HealthPal 透過 HealthKit 匯入。圖中的同步標記只顯示 Apple 來源。*

## 產品體驗

**01 · 拍下藥袋，核對後匯入用藥。** 一次上傳多張藥袋照片，對照原始藥袋確認藥名、每次劑量和服用頻率。修正辨識結果後，就能匯入清單並設定提醒。

**02 · 拍一張餐點照，記下這餐的營養。** AI 估算熱量、蛋白質、脂肪與碳水化合物。存入飲食日誌後，就能回顧每餐內容與當日總量。照片難以呈現實際份量和用油量，數值僅供參考。

**03 · 量完血壓，回診前看趨勢。** OMRON 血壓計的讀數同步至 Apple「健康」後，HealthPal 透過 HealthKit 匯入。使用者可以按量測時間查看收縮壓與舒張壓，回顧不同日期的變化。

## 個人貢獻

**畢業專題期間 · 團隊組長。** 我負責 App 整體架構、Flutter 首頁與六個分頁的導覽，以及 Firebase 後端串接。我實作餐點照片的 AI 辨識，接手各模組尚未完成的後端整合，修正跨頁面資料不一致的問題，並與組員共同開發健康分析功能。

**畢業後 · 個人延伸開發。** 我在原有的用藥流程加入處方箋辨識，並透過 HealthKit 將 OMRON 血壓計的讀數同步到 iOS App，在健康紀錄中顯示量測結果。

<details>
<summary>展開畢業專題期間的完整分工</summary>

| 工作範圍 | 我負責的實作 |
| --- | --- |
| App 架構與導覽 | 設計系統架構，實作 Flutter 主程式入口、六個分頁的導覽，以及總覽介面與功能。 |
| Firebase 後端 | 建立 Firebase 專案與 Firestore 資料庫，設定資料庫安全規則及 iOS SDK。建立共用驗證服務，整合註冊、登入、登出與密碼重設。 |
| AI 餐點辨識與健康分析 | 負責從餐點照片辨識食物並估算熱量，並與組員共同開發 AI 健康分析功能。 |
| 健康紀錄與提醒 | 擴充睡眠與運動紀錄，參與用藥日誌介面與功能開發，實作用藥、漏服、血糖與血壓提醒。 |
| 家庭共享與報告 | 實作家庭關係設定、健康數據共享與報告匯出，整合各模組並修復錯誤。 |

</details>

## 系統架構

![Flutter 介面與服務層串接 Firebase、AI 閘道及 iOS 裝置服務](docs/readme/zh-TW/flow.svg)

[查看完整尺寸架構圖 ↗](docs/readme/zh-TW/flow.svg)

Flutter 畫面負責顯示紀錄和接收輸入，共用服務負責登入驗證、健康資料匯入與提醒排程。部分畫面也直接讀取 Firestore。HealthPal 預設透過 Firebase Cloud Functions 處理 AI 請求。閘道會先驗證使用者身分並檢查使用配額，再將請求轉交 GPT-4o。

## 工程設計亮點

### 01 · AI 結構化輸出與資料可靠性

HealthPal 使用 **JSON Schema** 分別定義處方箋辨識與餐點分析的回傳欄位及資料型別，再由 Dart 驗證回傳資料。

![影像驗證、模型辨識與欄位檢查後，分別進入處方核對和飲食紀錄流程](docs/readme/zh-TW/pipeline.svg)

[查看完整尺寸 AI 流程圖 ↗](docs/readme/zh-TW/pipeline.svg)

即使格式正確，AI 仍可能讀錯欄位的含義。例如，藥袋上的「**每次 1 顆、每天 2 次**」可能被讀成「**每次 2 顆、每天 1 次**」。兩者的每日總量相同，服用方式卻不同。只檢查格式或每日總量，都無法發現這類語義錯誤。

HealthPal 依照兩種情境的風險，採取不同的處理方式。

- **處方箋辨識**採用人工覆核（Human-in-the-Loop）。使用者先對照原始藥袋，核對並修正藥名、劑量與頻率，確認後再匯入用藥紀錄。
- **餐點分析**以估算值呈現熱量、蛋白質、脂肪與碳水化合物，因為單張照片難以準確判斷食物份量與烹調用油量。

### 02 · AI 上下文管理

把所有歷史紀錄送給模型會增加輸入量，只取最近幾筆又可能遺漏資料。HealthPal 用 `Future.wait` 平行查詢各類紀錄，並依用途限制時間範圍與筆數。

| 資料來源 | 查詢期間 | 最多納入筆數 |
| --- | --- | ---: |
| 健康紀錄 | 近 30 天 | 100 |
| 用藥日誌 | 近 7 天 | 50 |
| 飲食紀錄 | 近 7 天 | 50 |
| 藥品清單 | 不限日期 | 100 |

用藥日誌和藥品清單各多查一筆，藉此判斷是否還有資料未納入。若用藥資料不完整，提示詞會要求模型省略服藥依從率百分比。

### 03 · 重試與多裝置操作下的資料一致性

手機斷線時，處方可能已經存入雲端。HealthPal 在同一筆交易中寫入整批藥品與提交紀錄，重試前先查這筆紀錄，避免重複新增。兩台裝置同時勾選同一次服藥時，交易會重新讀取服藥狀態，再一起更新日誌與庫存。

[查看用藥庫存一致性測試](docs/medication-inventory.zh-TW.md)

### 04 · iOS 血壓資料同步

HealthKit 可能分開傳回收縮壓與舒張壓。系統為每筆收縮壓選取第一筆時間差小於 60 秒的舒張壓，再依收縮壓的量測時間產生固定識別碼，讓重複匯入的資料更新同一筆紀錄。

**設計限制。** 第一筆符合條件的讀數未必最接近量測時間。短時間內連續量測，也可能讓兩筆收縮壓配到同一筆舒張壓。

### 05 · 建置環境可重現性

本機能建置，雲端的 CocoaPods 卻發現 20 個 Flutter 外掛的校驗值與鎖定檔不符。CI 固定 Ruby 3.4.2 與 JSON 2.9.1，並在 CocoaPods 1.16.2 程序內檢查實際載入的版本。調整後，`pod install --deployment` 通過，建置完成後的 `Podfile.lock` 也維持不變。

兩個版本同時調整，這次結果無法單獨判定哪一個是主因。

[安裝失敗 #26](https://github.com/yjjj3/HealthPal/actions/runs/52183713232) · [修正提交 be0db18](https://github.com/yjjj3/HealthPal/commit/be0db18fb7ce8b687d860c30cb25982f908277f7) · [建置成功 #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127)

[查看十一項完整工程設計與程式碼索引](docs/engineering.zh-TW.md)

## 研究與評估

### 中英文藥名如何對應到同一項藥品？

同一種藥品可能同時印有中英文名稱，名稱相似的產品也可能有不同規格或劑型。這是**實體解析（Entity Resolution）**問題。當藥袋資訊不完整時，查詢藥品資料庫能否提高正確辨識率，同時避免把相似品項配錯？

### 已完成的離線評估

這次以人工建立的標準答案模擬模型回應，透過 `MockClient` 將回應交給 App 實際使用的處方解析與資料轉換流程。測試涵蓋 **16 個合成文字案例、18 筆藥品、350 個預期欄位**。全程未呼叫 GPT-4o，評分只衡量資料轉換前後與標準答案的一致性。

| 評估項目 | 人工輸入 | App 正規化後 |
| --- | ---: | ---: |
| 完全匹配的欄位 | 350 / 350 | 349 / 350 |
| 所有欄位皆匹配的案例 | 16 / 16 | 15 / 16 |
| 非預期補值 | 0 | 1 |

350 個欄位中，**169 個有已知值，181 個應維持未知（`null`）**。評分同時檢查 App 是否保留已知值，以及是否在未知欄位填入了原始資料未提供的值。

**唯一差異出現在案例 `S03`。** 測試資料只提供英文藥名 `SYNTH-03`，標準答案要求 `name` 維持 `null`。解析器把 `englishName` 複製到 `name`。正式提示詞也允許這樣補值，但離線測試沒有執行提示詞。

這個差異反映產品與評分規則對 `name` 的定義不同。若要保留原始資料，可統一提示詞、解析器和標準答案的欄位定義，將缺漏值保留為空，另由介面產生 `displayName`。

### 下一步研究方向：藥品資料庫輔助辨識

HealthPal 目前使用 GPT-4o 讀取藥袋。照片模糊時，模型可能讀對藥名，卻漏掉規格。假如同一種藥有兩種規格，單靠藥名就無法確定是哪一項。

為了檢驗查庫能否減少這類錯誤，預計建立一組由人工核對藥品識別碼的藥袋影像。每張圖片只辨識一次，再將**同一份模型輸出**交給兩種方法比較。

| 比較方法 | 如何判定藥品品項 |
| --- | --- |
| GPT-4o | 直接採用模型的辨識結果。 |
| GPT-4o＋藥品資料庫 | 用中英文藥名、規格與劑型查庫。若證據不足或有多個候選品項，標為「無法判定」，供使用者核對。 |

#### 研究假設

- **H1**　相較於直接採用模型輸出，查庫能提高藥品品項的正確辨識率。
- **H2**　相較於一律選取排名第一的候選品項，允許系統在證據不足時保留「無法判定」能降低錯誤配對率。
- **H3**　查庫能同時降低人工介入率，並縮短每張藥袋的核對總時間。

保守的配對規則可能增加使用者負擔。為了單獨檢驗 H2，計畫在查庫組內固定候選清單，只改變是否允許保留「無法判定」。

#### 六項評估指標

查庫能否減少錯配，同時讓使用者花更少時間校正？實驗將先用同一份人工標註評分，再讓使用者在相同介面核對兩組結果。

| 指標 | 衡量方式 |
| --- | --- |
| **正確辨識率** | 唯一對應到正確品項的比例。 |
| **錯誤配對率** | 配對到其他品項的比例。 |
| **無法判定率** | 漏辨識、資訊不足或有多個候選品項的比例。 |
| **人工介入率** | 需選取、補填或更正的比例。每筆只計一次，直接確認不計。 |
| **人工校正時間** | 只計已校正品項，從首次選取或編輯到確認的秒數中位數。 |
| **整體核對時間** | 每張藥袋從顯示結果到確認完成的秒數中位數，含閱讀及未修改就確認的時間。 |

四項比率都以全部人工標註的藥品筆數為分母。每筆人工標註的藥品只評一次。**校正前的正確、錯配與無法判定合計為 100%。** 漏辨識歸入無法判定，重複或多出的預測另計。後三項衡量使用者負擔。

例如，系統列出兩種規格，使用者對照藥袋後選定其中一種，就算一次人工介入。若系統已正確列出規格，使用者核對後直接確認，就不計入。無論哪種情況，使用者都須核對劑量、頻率與療程。

> 目前已完成處方資料解析與轉換的離線驗證。真實藥袋的辨識表現、查庫效果與人工校正負擔仍待實驗驗證。

[查看評估方法、案例分析與研究限制 →](docs/prescription-evaluation.zh-TW.md)

## 測試與驗證

### Ubuntu 自動化測試與 macOS 原生建置

**348 項通過 · 1 項跳過 · 0 項失敗**　[GitHub Actions 第 27 次執行](https://github.com/yjjj3/HealthPal/actions/runs/52189828127) · `be0db18` · 2026-12-28

Ubuntu 執行自動化測試，macOS 26 使用 Xcode 26.6 建置 iOS App。頁首徽章追蹤 `main` 最新推送狀態，下表保留這次執行的結果。

| 執行環境 | 驗證內容 | 結果 |
| :--- | :--- | :---: |
| Ubuntu | Flutter 靜態分析 | ✅ 0 個錯誤 |
| Ubuntu | Flutter 自動化測試 | ✅ 301 通過，1 跳過 |
| Ubuntu | Python 離線評估工具 | ✅ 18/18 |
| Ubuntu | Node.js AI 閘道 | ✅ 11/11 |
| Ubuntu | Firestore 安全規則 | ✅ 18/18 |
| macOS | CocoaPods 嚴格安裝及鎖定檔檢查 | ✅ 55 個 Pods，鎖定檔未變更 |
| macOS | iOS 16 最低版本與 Widget 型別檢查 | ✅ 裝置及模擬器 SDK 均通過 |
| macOS | iOS 裝置版 Debug 建置（免簽署） | ✅ 建置成功 |
| macOS | 確認 App 內含 Widget 執行檔 | ✅ 通過 |

測試總數只計入四組自動化測試。靜態分析另有 10 項警告與 348 項提示，依目前設定不阻擋建置。

一般 CI 未設定 `HEALTHPAL_EVAL_OUTPUT`，[處方評估測試](test/prescription_eval_driver_test.dart#L251) 會依設計跳過。349／350 的欄位匹配結果來自[另行執行的離線評估](docs/AI_OFFLINE_EVALUATION.md)。

**驗證範圍**　雲端建置確認 App 和 Widget 可編譯並完成封裝。本機另通過 iOS 18.2 x86_64 模擬器建置。實際量測、資料同步與通知送達另以 iPhone 手動驗證。

<details>
<summary><strong>執行 Flutter、後端、規則與 Python 測試</strong></summary>

先安裝 Flutter 相依套件、Node.js、npm、Firebase CLI、Java 21 以上及相容的 Firestore Emulator。執行 Flutter 測試前先完成 [Firebase 設定](#安裝與執行)，確認已有 `lib/firebase_options.dart`。

```sh
flutter pub get --enforce-lockfile
flutter analyze --no-pub \
  --no-fatal-infos \
  --no-fatal-warnings
flutter test --no-pub
npm ci
npm --prefix functions ci
npm --prefix functions test
npm run test:rules
python3 -B -m unittest discover \
  -s tool/ai_dry_run \
  -p 'test_*.py'
```

規則測試使用本機模擬器與 `demo-healthpal-priority1`。

</details>

### iPhone 實機功能驗證

我在 iPhone 上安裝並啟動 HealthPal，親自完成以下七項操作。其中 OMRON 血壓同步已完成一次端到端驗證。

✅ 表示已在 iPhone 實機完成驗證。

| 驗證項目 | 實際驗證內容 | 結果 |
| :--- | :--- | :---: |
| OMRON 血壓同步 | 實體血壓計讀數經 OMRON App 同步至 Apple「健康」，授權後由 HealthPal 透過 HealthKit 匯入並顯示。 | ✅ |
| 處方箋辨識 | 拍攝藥袋，核對辨識結果後匯入用藥清單。 | ✅ |
| AI 餐點分析 | 拍攝餐點後，查看 AI 估算的營養成分。 | ✅ |
| 用藥提醒 | 設定用藥時間後，iPhone 在排定時間收到本機通知。 | ✅ |
| 背景通知 | 關閉 App 或鎖定螢幕後，仍收到用藥提醒。 | ✅ |
| 家庭共享 | 使用兩個帳號，確認一方可查看另一方分享的健康資料。 | ✅ |
| PDF 健康報告 | 從 App 匯出 PDF 格式的健康報告。 | ✅ |

以上紀錄確認功能在測試情境下可完成。AI 辨識準確率與營養估算誤差仍需另行量測。

**待進一步驗證**　長期同步穩定性、短時間連續量測的血壓配對，以及跨裝置離線操作後重新連線的資料一致性。

## 技術與開發環境

| 系統層級 | 使用技術 |
| --- | --- |
| iOS 應用程式 | Flutter 與 Dart 實作介面及應用邏輯，Swift 用於 iOS 小工具 |
| 健康資料與提醒 | Apple HealthKit、本機通知 |
| 後端服務 | 以 JavaScript 撰寫 Firebase Cloud Functions，在 Node.js 上執行 |
| 資料與存取控制 | Cloud Firestore、Firebase Authentication、Firestore Security Rules |
| AI 模型整合 | OpenAI API、GPT-4o、JSON Schema、Dart 欄位驗證 |
| 評估工具 | Python 腳本用於離線評估與 iOS 相容性檢查 |

<details>
<summary>開發環境與工具</summary>

我在 macOS 上使用 **Visual Studio Code（VS Code）** 撰寫 Flutter 與 Dart 程式，並透過 **Xcode** 設定與建置 iOS App。

| 開發流程 | 使用工具 |
| --- | --- |
| 版本控制 | Git、GitHub |
| 後端部署 | Firebase CLI |
| 自動化測試 | Flutter Test、Node.js 內建測試工具、Firestore Emulator |
| 持續整合 | GitHub Actions · Ubuntu · macOS 26 |

</details>

## 隱私與資料處理

HealthPal 預設透過後端閘道將 AI 請求送往 OpenAI。只有 Debug 版本在明確將 `AI_GATEWAY_URL` 設為空字串，並透過 `OPENAI_API_KEY` 提供開發金鑰時，才可直接連線至 OpenAI。正式版本不會讀取用戶端的金鑰。

藥袋照片可能含有身分資訊，健康分析提示詞也可能包含使用者姓名、病史、用藥、飲食及量測紀錄。

展示時請使用模擬資料，上傳前先移除圖片中的個資。從提示詞移除姓名及自動遮蔽藥袋個資仍待實作。AI 輸出需經核對，不能作為診斷依據。

### 隱私改善計畫

- **資料最小化**　從健康分析請求移除姓名。
- **影像遮蔽**　在裝置端遮蔽藥袋個資，送出前讓使用者預覽。
- **回歸測試**　使用虛構姓名與藥袋，檢查送出的請求是否仍含識別資料。

## 安裝與執行

在 macOS 準備 Xcode 和 Python 3。建議先建置免簽署裝置版，模擬器另有架構限制。

<details>
<summary>第 27 次 CI 驗證的工具版本</summary>

| 工具 | 版本 |
| --- | --- |
| Flutter / Xcode | 3.41.9 / 26.6 |
| Ruby / JSON gem | 3.4.2 / 2.9.1 |
| CocoaPods / Xcodeproj | 1.16.2 / 1.28.1 |
| Node.js / Java / Firebase CLI | 22 / 21 / 15.1.0 |

請對照 [CI 啟動設定](.github/workflows/validate.yml) 檢查 CocoaPods 實際載入的版本。僅安裝指定 gem 仍可能載入其他版本。

</details>

### 1. 設定開發環境

以下步驟適用於全新副本，請保留已有的本機設定。CI 使用的示範 Firebase 設定只供編譯。

準備 Flutter、Xcode、CocoaPods、Firebase CLI 與 FlutterFire CLI，依照 `pubspec.lock` 和 `ios/Podfile.lock` 使用相容版本。在自己的 Firebase 專案啟用需要的服務，核對登入、HealthKit 與 App Groups 設定。

```sh
flutterfire configure \
  --project YOUR_PROJECT_ID \
  --platforms=ios
cp .env.development.example.json \
  .env.development.json
```

在本機設定檔填入自己的 `AI_GATEWAY_URL`，將 `OPENAI_API_KEY` 留空。請勿提交金鑰、簽署憑證或真實健康資料。詳見 [Gateway 設定](docs/TECHNICAL_DETAILS.md#gateway-設定)。

### 2. 免簽署建置與檢查

```sh
flutter pub get --enforce-lockfile
(cd ios &&
  pod install --deployment)
python3 \
  tool/check_ios_compatibility.py
flutter build ios --debug \
  --no-codesign --no-pub
git diff --exit-code -- \
  ios/Podfile.lock pubspec.lock
```

此流程產生 `Runner.app`，不會安裝到手機。若校驗值不符，請先比對 Ruby 與 JSON 執行環境，保留鎖定檔供排查。

### 3. iPhone 實機執行與模擬器限制

**iPhone 實機**　用 Xcode 開啟 `ios/Runner.xcworkspace`，為 Runner 和 Widget 設定簽署與共用 App Group。連接已信任的手機，以 `flutter devices` 查詢裝置 ID，啟動後依功能授權。

```sh
cfg=.env.development.json
flutter run -d YOUR_DEVICE_ID \
  --dart-define-from-file="$cfg"
```

**模擬器**　鎖定的 ML Kit 套件限制 arm64 模擬器建置。本機曾通過 iOS 18.2 x86_64 組態，雲端的模擬器檢查只涵蓋 Widget 型別。[相容性與目的地選擇](docs/TECHNICAL_DETAILS.md#ios-相容性)

## 技術文件

- [工程設計筆記 · 十一項實作與程式碼索引](docs/engineering.zh-TW.md)
- [處方箋離線評估 · 合成案例與評分方式](docs/prescription-evaluation.zh-TW.md)
- [用藥庫存一致性 · 交易與取消操作](docs/medication-inventory.zh-TW.md)
- [測試目錄](test/) · [持續整合流程](.github/workflows/validate.yml)
- [工程案例](docs/ENGINEERING_CASE_STUDIES.md) · [iOS 建置細節](docs/TECHNICAL_DETAILS.md#ios-build-ci)
