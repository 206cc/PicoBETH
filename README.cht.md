![images1-1](docs/Pico_Logo.png)

[![cht](https://img.shields.io/badge/lang-cht-green.svg)](README.cht.md)
[![en](https://img.shields.io/badge/lang-en-red.svg)](README.md)

# PicoBETH
**PicoBETH** (Raspberry Pico Badminton Electronic Tension Head) 是一個開源專案，讓擁有機械式穿線機的愛好者可以自行製作電子拉線機頭。只要具備基本的程式能力，就能輕鬆完成。

> 設計理念：便宜、簡單、精準

## 現有主要功能與特點

目前韌體版本為 **v3.00**，完整操作方式請參閱[操作與設定指南](docs/1.Operation_and_Settings_Guide.cht.md)。

> [!WARNING]
> **v3.00A 目前是測試版本。** 如果使用上遇到問題，請更新 `main.py` 換回 [v2.93](https://github.com/206cc/PicoBETH/blob/v2.93/main.py)，並到[討論區](https://github.com/206cc/PicoBETH/discussions)回報。

> [!NOTE]
> **關於網球拍：** 我平常沒有在穿網球拍，網球的高張力部分只做過循環張緊的可靠度測試，缺少實際穿線的經驗。如果你用 PicoBETH 穿網球拍時遇到問題，歡迎到[討論區](https://github.com/206cc/PicoBETH/discussions)回報，並附上設定張力，以及滑台、荷重元和驅動器的型號，會更容易找出原因。

羽球拍穿線 DIY 縮時紀錄

[![DEMO VIDEO2](https://img.youtube.com/vi/RFc14mfGkBw/0.jpg)](https://www.youtube.com/watch?v=RFc14mfGkBw)

### 功能
- **磅／公斤顯示及設定**（LB 或 KG 二選一）
- **預拉 (Pre-Stretch)**，可設定[預拉放鬆程度](docs/1.Operation_and_Settings_Guide.cht.md#預拉放鬆程度-ps-relax)
- **自動恆拉 (Constant-Pull)**
- **打結加磅 (Knot)**
- **張力設定檔 (PF)**，儲存與快速切換常用的張力設定
- **張緊中手動調整張力**
  - 以 **0.5 LB**（KG 單位為 0.5 KG）為單位進行微調
- **張力校正**
- **穿線計時器**
- **張力計數器與開機計數器**
- **9 段速度切換**
- **蜂鳴器音量**三段可調，也可關閉
- **硬體測試、可靠度測試與系統日誌**，可直接在 LCD 上操作
- 張力範圍 **15 LB 起**，上限依**螺桿滑台**與 **Load Cell** 規格而定
  - 預設上限 35 LB，穿網球拍請參閱[最大張力設定](docs/1.Operation_and_Settings_Guide.cht.md#9-2-最大張力設定)

### 特點
- **0.05 LB 高精度**
  - 張力經校正後，在特定條件下可終身免再校正
  - 需使用 SparkFun HX711 並開啟 80Hz
  - [參考影片](https://youtu.be/VatD7uEJkGc)
- **低功耗**
  - 僅需 DC 19V 4A 電源
- **UPS 不斷電**
  - 使用 5 顆 18650 電池，至少可支援完成一次穿線
- **緊湊設計**
  - 尺寸約 38(L) × 15(W) × 15(H) cm，重量約 3.5 kg
- **結構簡單、成本低且易於維修**
  - 所有元件皆易於取得且價格低廉
- **高耐用性**
  - 已完成超過 100 萬次張緊可靠度測試（2024/8 至 2024/12/28），未發現任何硬體故障。[100 萬次影片](https://youtube.com/shorts/kR_JLVGHwB8)

> [!CAUTION]  
> **請務必使用 mpython 1.25.0 版本**
> 經測試發現，**mpython 1.26.0 及之後的版本**，步進馬達的運作速度約比 **1.25.0 版本慢 30%**。  
> 若您在[系統資訊](docs/1.Operation_and_Settings_Guide.cht.md#系統資訊)（`1-6 System Info`）中觀察到 **MR 值介於 1.10～1.25**，表示運作正常（mpython 1.25.0）。  
> 若 MR 值約為 **0.8x**，則代表您使用的是 **錯誤的 mpython 版本（1.26.0 或以上）**。
>
> **請參閱詳細說明與降版教學：** [MicroPython 1.25 說明](docs/2.Hardware_Setup.cht.md#micropython-125-%E7%89%88%E6%9C%AC%E8%A6%81%E6%B1%82)

> [!IMPORTANT]
> **v3.00 起建議以 DM542C（Type A）做為首選步進馬達驅動器**，市面上的 TB6600 劣質品太多，有一些使用者反饋過，我自己也遇到過。穿網球拍時，請將驅動器的電流 DIP 調到最大。詳見[步進電機驅動器](docs/2.Hardware_Setup.cht.md#步進電機驅動器)。

## v3.00 更新重點

- 設定選單改為 ZeroBETH 風格的 1-1～1-7 分頁
- 新增[張力設定檔 (PF)](docs/1.Operation_and_Settings_Guide.cht.md#張力設定檔-pf)
- 顯示單位改為 LB 或 KG 二選一
- 蜂鳴器改為音量 Off／L1／L2／L3
- 可靠度測試可選擇羽球或網球範圍（網球範圍需使用 50kg Load Cell）

完整比較請參閱[從 v2.93 更新的主要差異](docs/1.Operation_and_Settings_Guide.cht.md#從-v293-更新的主要差異)，更新步驟請參閱[韌體更新](docs/3.Maintenance_and_Logs_Guide.cht.md#韌體更新)。

> [!CAUTION]
> 安裝或更新時，請確認 Pico 上有 `main.py`，以及 `src` 資料夾內的 `hx711.py`、`lcd_api.py`、`pico_i2c_lcd.py`、`pico_i2c_lcd2.py`。

### Wi-Fi OTA 已停用

v3.00 起移除 Wi-Fi OTA 線上更新功能。原因是 Pico 的記憶體較少，透過 HTTPS 下載更新檔容易出問題，因此韌體改為透過電腦更新。OTA 功能之後會提供給使用 Pico 2 的 [PicoBETH-J](https://github.com/206cc/PicoBETH/discussions/83)。

## 開發專案與計畫

| 計畫項目           | 進度     | 備註                           |
| ------------------ | -------- | ------------------------------ |
| PicoBETH v3.00 | 測試中 | 全面更新操作介面，新增張力設定檔 (PF) 與改版的設定選單，並移除 Wi-Fi OTA。目前進行功能與穩定性測試。 |
| PicoBETH-J            | 開發中 | PicoBETH 的平行開發版本，保留原有「便宜、簡單、精準」的核心理念，朝向更標準化、整合度更高且易於製作與維護的硬體設計發展。包含全新結構、PCB、配線與電源配置等設計。詳見：[PicoBETH-J 開發討論](https://github.com/206cc/PicoBETH/discussions/83) |
| DM542 系列步進馬達控制器測試 | 結束 | 測試內容為將 TB6600 更換為 DM542、DM542C、DM542S，以評估其噪音改善效果及其在本專案中的適用性。詳見：[硬體製作、採購與維護](docs/2.Hardware_Setup.cht.md#步進電機驅動器) |
| 移植至 Raspberry Pi Zero | 已停止 | 將原先使用的 Raspberry Pi Pico 更換為 Raspberry Pi Zero，並進行程式碼移植。詳情請參閱專案頁面：[https://github.com/206cc/ZeroBETH/](https://github.com/206cc/ZeroBETH/)。由於 PicoBETH 效能已大幅提升，此移植專案已停止開發。 |
| 3D 列印輕量網球版本  | 結束   | 在 HW3D 架構，使用 50KG Load Cell 與 SGX 1605 滑台，進行 55 至 65 LB 循環張緊可靠度測試，張緊次數達 430,000+ 次後測試結束（Load Cell 張力感應異常）。 |
| 相容 Pico 2        | 結束 | 受到 RP2350-E9 BUG 的影響，已確認無法直接使用，請參閱 [`branch/pico2-issue`](https://github.com/206cc/PicoBETH/tree/branch/pico2-issue) |
| 可靠度測試         | 結束   | HW1 測試張緊次數已達 100 萬次，期間無任何硬體故障，測試結束。 |
| 適用網球拍         | 結束   | 在 HW2 架構，使用 50KG Load Cell 與 GX80 1605 滑台進行了 75~85LB 循環張緊可靠度測試，張緊次數達 870,000+ 次後測試結束（Load Cell 金屬疲勞斷裂）。|
| 3D列印珠夾頭       | 結束   | 夾片耐用度不佳，停止開發 |

> [!NOTE]
> 對 **PicoBETH-J** 的開發過程有興趣，可以追蹤 Instagram [@picobeth_](https://www.instagram.com/picobeth_/)。PicoBETH-J 的開發紀錄、製作與測試進度將主要分享於此。

## 專案起源
一年前，我參加公司社團而開始接觸羽毛球，也對穿線產生濃厚興趣。買了重錘式穿線機後，原本打算再添購電子拉線機頭，最後決定運用自己所學的知識動手設計。這個專案就是結合 Raspberry Pico、張力傳感器、微動開關和按鈕的成果。

**PicoBETH 全系列**
![img_hw_family](docs/img_hw_family.jpg)

**HW 1.5 完成品** (舊版本，停止更新) [製作合集](https://youtu.be/uJVE3YFJtJA)
![img_final_machine](docs/img_final_machine.jpg)

![PicoBETH HW 1.5](docs/img_HW1.5_3D.jpg)  
[View 3D Model on Tinkercad](https://www.tinkercad.com/things/5FHNO85KUK4-picobeth-hw-15-for-badminton-stringing?sharecode=hBukCj4giq4Q9J8Fq-s8H5lIKzbYCcOiwuyQ-TE8oRA)

**HW 2.0 完成品** 
![img_final_machine](docs/img_final_machine_hw2.jpg)

![PicoBETH HW 2.0](docs/img_HW2.0_3D.jpg)  
[View 3D Model on Tinkercad](https://www.tinkercad.com/things/gW2eyW052h4-picobeth-hw-20-for-badminton-stringing?sharecode=Maq9iaeRmlb3yHHCTIYZC1jmwOv0plqlq70pMMMWHQw)

**HW 3D Print 完成品 (全部由 3D 列印)**
![HW3DP](docs/img_HW3DP.jpg)

![PicoBETH HW 3D-Printed Version](docs/img_HW3DP_3D.jpg)  
PicoBETH HW 3D 列印分支 [`branch/3d-printed`](https://github.com/206cc/PicoBETH/tree/branch/3d-printed/README.cht.md)

**穿線展示影片**

[![VIDEO](https://img.youtube.com/vi/mMpsa_LFCbM/0.jpg)](https://www.youtube.com/watch?v=mMpsa_LFCbM)

# 警告
如果你的穿線機結構不夠堅固，請勿進行此專案。結構不夠堅固的平台在張緊時會變形，可能導致球拍損壞。

> [!CAUTION]
> 非常重要：如果你的穿線機是簡易型平台，請先補強結構。

# 其他說明文件

- [操作與設定指南](docs/1.Operation_and_Settings_Guide.cht.md)
- [硬體製作、採購與維護](docs/2.Hardware_Setup.cht.md)
- [維護與日誌管理指南](docs/3.Maintenance_and_Logs_Guide.cht.md)
- [常見問題解答(FAQ)](docs/4.FAQ.cht.md)
- [Pico 線譜](docs/5.Pico_Stringing_Pattern.cht.md)
- [研究室](docs/6.Research_Lab.cht.md)

# 分支

| 分支名稱                        | 說明                             |
|----------------------------------|----------------------------------|
| [`imp/beadclip-btn@jpliew`](https://github.com/206cc/PicoBETH/tree/imp/beadclip-btn%40jpliew) | 改良式珠夾啟動按鍵                |
| [`branch/3d-printed`](https://github.com/206cc/PicoBETH/tree/branch/3d-printed) | HW 3D 列印分支                |
| [`branch/tennis`](https://github.com/206cc/PicoBETH/tree/branch/tennis) | 適用網球拍              |
| [`branch/pico2-issue`](https://github.com/206cc/PicoBETH/tree/branch/pico2-issue) | Pico2 問題              |


# 支援
有任何問題，可以在 YouTube 影片下方留言。完成專案後，歡迎到[討論區](https://github.com/206cc/PicoBETH/discussions)分享你的成果照片。

# 致謝

- [HX711 驅動模組適用於 Raspberry Pi Pico](https://github.com/endail/hx711-pico-mpy)
- [2004 I2C 液晶顯示模組適用於 Raspberry Pi Pico](https://github.com/T-622/RPI-PICO-I2C-LCD)

# License

- **Source Code**: Licensed under the Apache License 2.0
- **Hardware Design**: Distributed under the CERN Open Hardware Licence v2 - Weakly Reciprocal
