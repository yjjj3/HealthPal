[返回 HealthPal 首頁](../README.zh-TW.md) · [English](engineering.md) · **繁體中文**

# iOS 核心技術與工程挑戰


| 核心技術 | 工程問題與實作方式 |
| :--- | :--- |
| **處方與餐點影像辨識**<br>GPT-4o · JSON Schema | **「每次 2 顆」和「每天 2 次」都有數字 2，填錯欄位就會改變用藥資訊。** HealthPal 分別定義處方與餐點的回傳格式，讓模型將劑量、頻率或營養估算填入指定欄位。Dart 檢查格式後，使用者仍須對照藥袋確認內容。 |
| **AI 請求與配額控制**<br>Cloud Functions | **只剩一次 AI 額度時，兩個同時送出的請求可能都讀到「還有一次」。** 後端驗證身分後，在同一筆 Firestore 交易中檢查並更新個人與全站用量，避免兩個請求都用掉最後一次額度。 |
| **AI 上下文管理**<br>Context Engineering · `Future.wait` | **只取近期資料能減少 AI 輸入量，卻可能漏掉部分用藥紀錄。** 系統平行查詢各類資料，分別限制期間與筆數。用藥日誌和藥品清單各多查一筆，藉此判斷資料是否被截斷。若資料不完整，提示詞會要求模型不要推算服藥依從率。 |
| **處方儲存與重試**<br>Firestore · Idempotency | **手機在儲存時斷線，處方可能已經寫入雲端。** App 先為每種藥品分配固定 ID，再將整批藥品和一筆提交紀錄一起寫入。重試時若查到這筆紀錄，就跳過寫入，避免重複新增或把後來刪除的藥品加回來。 |
| **服藥紀錄與庫存一致性**<br>Firestore Transactions | **兩台裝置同時勾選同一次服藥，庫存可能被扣兩次。** 系統在交易中重新讀取服藥狀態，確認是否需要扣庫存，再一起更新狀態、庫存與日誌。取消時依日誌記下的實際扣除量回補。 |
| **服藥紀錄完成率**<br>Event Reconstruction | **同一時段先勾選、取消、再勾選，會留下三次操作，卻只完成一次紀錄。** 系統以每個時段最後一次有效操作判定狀態，再計算已到期的固定時段中有多少比例記為已服用。資料不足時不顯示百分比。 |
| **用藥提醒排程**<br>Local Notifications | **多種藥品的長期提醒可能排不進 App 預留的 60 個通知名額。** 每次重排時，系統先扣除其他待發通知，再依時間先後安排未來 30 天的用藥提醒，並追蹤每種藥實際排到哪一天。 |
| **血壓配對與同步去重**<br>HealthKit · SHA-256 | **同一次量測的收縮壓和舒張壓可能分開傳回，同一筆資料也可能重複匯入。** 系統為每筆收縮壓選取第一筆時間差小於 60 秒的舒張壓，再用來源 ID 的雜湊值定位同一筆紀錄。短時間內連續量測仍可能誤配。 |
| **家庭分享授權**<br>Firestore Security Rules | **家人退出後重新加入，舊的分享設定可能仍留在資料庫。** 每次讀取時，規則會核對雙方的家庭關係、目前的邀請 ID 和允許查看的資料類別。舊設定綁定的是上一次邀請，因此無法沿用。 |
| **Ubuntu 測試與 macOS 建置**<br>GitHub Actions · Ubuntu · macOS | Flutter 測試通過後，iOS 原生套件仍可能無法編譯。Ubuntu 執行測試，macOS 另以裝置與模擬器 SDK 檢查 Widget，再建置免簽署裝置版並確認 App 和 Widget 執行檔都存在。 |
| **建置環境可重現性**<br>Ruby · JSON · CocoaPods | 第 26 次執行有 20 個外掛的校驗值不符。只調整本機規格檔的空陣列換行，就能重現全部 20 個差異。第 27 次固定 Ruby 3.4.2 與 JSON 2.9.1，在 CocoaPods 程序內確認版本，保留 `pod install --deployment`，建置後再檢查鎖定檔。兩者同時調整，無法單獨歸因於其中一項。 |

## 查看 AI 用量限制、同步規則與程式碼

| 實作位置 | 處理方式 |
| --- | --- |
| [Cloud Functions](../functions/index.js) · [AI 用戶端](../lib/services/ai/ai_client.dart) | 後端保管金鑰、驗證 Firebase ID Token，並以交易更新配額。每人每分鐘 10 次、每日 50 次，全站每日 1,000 次。用戶端只在明確限流時重試，逾時不自動重送。次數限制不能保證費用上限。 |
| [健康分析資料查詢](../lib/repositories/health_context_repository.dart) | 近 30 天最多 100 筆健康紀錄，近 7 天各取最多 50 筆用藥與飲食紀錄，另取最多 100 筆藥品。用藥日誌和藥品清單分別標記是否截斷。 |
| [療程排程](../lib/services/medication_reminder_planner.dart) · [完成率計算](../lib/services/medication_adherence.dart) | 排程以 60 則通知為預算，扣除其他已排通知。完成率只計算已到期的固定時段，排除已刪除及按需要服用的藥品。 |
| [血壓配對](../lib/services/health_platform_service.dart) | 配對找到第一筆符合條件的舒張壓就停止搜尋，因此可能略過時間更接近的讀數，也可能重複使用同一筆舒張壓。 |
| [同步寫入](../lib/services/health_record_sync_store.dart) | 以來源 ID 的 SHA-256 摘要產生固定文件 ID，舊紀錄沿用原有 ID，每批最多寫入 400 筆。 |
| [共享規則](../firestore.rules) · [工作階段](../lib/services/logout_coordinator.dart) | 未明確同意的欄位預設不分享。非同步操作核對使用者 ID 與工作階段版本，即使重新登入同一帳號，也能辨認過期的回應。 |

[處方離線評估](prescription-evaluation.zh-TW.md) · [用藥庫存案例](medication-inventory.zh-TW.md)

## 建置驗證紀錄

[安裝失敗 #26](https://github.com/yjjj3/HealthPal/actions/runs/52183713232) · [修正提交 be0db18](https://github.com/yjjj3/HealthPal/commit/be0db18fb7ce8b687d860c30cb25982f908277f7) · [建置成功 #27](https://github.com/yjjj3/HealthPal/actions/runs/52189828127)

模擬器 SDK 用於檢查 Widget 的 Swift 型別。免簽署裝置建置另外檢查 App 內是否包含 Widget 執行檔。HealthKit 授權及通知送達由實機驗證。

[建置步驟](../README.zh-TW.md#安裝與執行) · [實機紀錄](../README.zh-TW.md#iphone-實機功能驗證)
