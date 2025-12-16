# 🎞️ 智能 GIF 壓縮工具

一個使用 [gifsicle](https://www.lcdf.org/gifsicle/) 進行高品質 GIF 壓縮的 Python 工具，能夠自動將 GIF 檔案壓縮至指定大小。

## ✨ 功能特色

- **智能二分搜尋** - 自動找到最佳壓縮比例，在保持最佳畫質的同時達到目標檔案大小
- **批次處理** - 一次處理目錄中所有 GIF 檔案
- **多重壓縮方法** - 支援像素尺寸縮放與參數縮放兩種方式
- **自動驗證** - 壓縮前驗證 GIF 檔案完整性
- **靈活設定** - 可自訂目標大小和輸入目錄

## 📋 系統需求

- Python 3.6+
- [gifsicle](https://www.lcdf.org/gifsicle/) - 需先安裝並加入系統 PATH
- Pillow (PIL) - Python 影像處理套件

## 🚀 安裝

### 1. 安裝 gifsicle

**Windows:**
- 從 [gifsicle 官網](https://www.lcdf.org/gifsicle/) 下載 Windows 版本
- 解壓縮後將 `gifsicle.exe` 加入系統 PATH

**macOS:**
```bash
brew install gifsicle
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install gifsicle
```

### 2. 安裝 Python 依賴

```bash
pip install Pillow
```

## 📖 使用方法

### 基本使用

將腳本放在包含 GIF 檔案的目錄中執行：

```bash
python gif_compressor.py
```

預設會將所有 GIF 壓縮至 **256 KB** 以下。

### 自訂目標大小

```bash
python gif_compressor.py [目標大小KB]
```

例如，壓縮至 128 KB：
```bash
python gif_compressor.py 128
```

### 指定輸入目錄

```bash
python gif_compressor.py [目標大小KB] [輸入目錄]
```

例如：
```bash
python gif_compressor.py 256 ./my_gifs
```

## 📁 輸出

壓縮後的 GIF 檔案會儲存在 `compressed_gifs` 目錄中，保留原始檔名。

## ⚙️ 壓縮流程

1. **檔案驗證** - 檢查 GIF 檔案是否完整有效
2. **大小檢查** - 若已符合目標大小則直接複製
3. **gifsicle 測試** - 確認 gifsicle 能正常處理該檔案
4. **二分搜尋壓縮** - 使用二分法找到最佳縮放比例
5. **多方法嘗試** - 若第一種方法失敗，自動嘗試備用方法

## 📊 範例輸出

```
=== 智能 GIF 壓縮工具 ===
使用 gifsicle 進行高品質壓縮

✓ gifsicle 已找到
  版本: 1.94
搜尋目錄: C:\Users\user\gifs
找到 3 個 GIF 檔案
目標大小: 256 KB
輸出目錄: compressed_gifs
--------------------------------------------------
正在處理: animation.gif
  原始大小: 512.3 KB
  使用像素尺寸方法...
    嘗試 55%: 280.1 KB
    嘗試 45%: 198.5 KB
    嘗試 50%: 245.2 KB
  ✓ 壓縮完成: 50% -> 245.2 KB
--------------------------------------------------
處理完成: 3/3 個檔案成功壓縮
✅ 所有壓縮檔案已儲存至: C:\Users\user\gifs\compressed_gifs
```

## 🔧 API 使用

也可以在 Python 程式碼中直接使用：

```python
from gif_compressor import GifCompressor

# 建立壓縮器實例，目標 128KB
compressor = GifCompressor(target_size_kb=128, output_dir="output")

# 壓縮單一檔案
compressor.find_optimal_compression("input.gif", "output.gif")

# 批次處理目錄
compressor.process_directory("./gifs")
```

## 📝 授權

MIT License

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！
