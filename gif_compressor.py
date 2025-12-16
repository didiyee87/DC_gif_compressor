import os
import subprocess
import shutil
from pathlib import Path
import sys
from PIL import Image

class GifCompressor:
    def __init__(self, target_size_kb=256, output_dir="compressed_gifs"):
        self.target_size_bytes = target_size_kb * 1024
        self.output_dir = output_dir
        self.temp_dir = "temp_compression"

    def check_gifsicle(self):
        """檢查 gifsicle 是否可用"""
        try:
            result = subprocess.run(["gifsicle", "--version"], capture_output=True, text=True, check=True, encoding='utf-8', errors='ignore')
            print("✓ gifsicle 已找到")
            print(f"  版本: {result.stdout.strip().split()[1] if result.stdout else '未知'}")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("✗ 找不到 gifsicle，請先安裝 gifsicle")
            print("下載地址: https://www.lcdf.org/gifsicle/")
            return False

    def get_file_size(self, filepath):
        """取得檔案大小（bytes）"""
        return os.path.getsize(filepath)

    def verify_gif(self, filepath):
        """驗證 GIF 是否為有效檔案"""
        try:
            with Image.open(filepath) as img:
                img.verify()
            return True
        except Exception as e:
            print(f"  ✗ GIF 檔案驗證失敗: {e}")
            return False

    def test_gifsicle_basic(self, input_path):
        """測試 gifsicle 基本功能"""
        temp_test = os.path.join(self.temp_dir, "gifsicle_test.gif")
        simple_cmd = ["gifsicle", input_path, "-o", temp_test]

        try:
            result = subprocess.run(
                simple_cmd,
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                errors='ignore'
            )
            if os.path.exists(temp_test):
                size = self.get_file_size(temp_test)
                print(f"  gifsicle 基本測試成功: {size / 1024:.1f} KB")
                os.remove(temp_test)
                return True
            else:
                print("  gifsicle 基本測試失敗: 未產生輸出檔案")
                return False
        except subprocess.CalledProcessError as e:
            print(f"  gifsicle 基本測試失敗: 命令執行錯誤")
            return False

    def compress_gif(self, input_path, output_path, resize_percent=100, optimize_level=3, delay=5):
        """使用百分比 (錯誤方式保留備用)"""
        cmd = [
            "gifsicle",
            f"-O{optimize_level}",
            f"--resize-fit-width", f"{resize_percent}%",
            f"--resize-fit-height", f"{resize_percent}%",
            input_path,
            "-o", output_path
        ]
        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                errors='ignore'
            )
            return True
        except subprocess.CalledProcessError:
            print(f"  壓縮失敗於 {resize_percent}% (gifsicle 錯誤)")
            return False

    def compress_gif_simple(self, input_path, output_path, resize_percent=100, optimize_level=3):
        """使用像素計算方式進行縮放壓縮"""
        try:
            with Image.open(input_path) as img:
                width, height = img.size
                new_width = int(width * resize_percent / 100)
                new_height = int(height * resize_percent / 100)
        except Exception as e:
            print(f"  ✗ 無法讀取 GIF 尺寸: {e}")
            return False

        cmd = [
            "gifsicle",
            f"-O{optimize_level}",
            f"--resize-fit-width={new_width}",
            f"--resize-fit-height={new_height}",
            input_path,
            "-o", output_path
        ]

        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                errors='ignore'
            )
            return True
        except subprocess.CalledProcessError:
            print(f"  壓縮失敗於 {resize_percent}% (像素壓縮)")
            return False

    def find_optimal_compression(self, input_path, output_path, max_attempts=10):
        """使用二分搜尋法找到最佳壓縮比例"""
        print(f"正在處理: {os.path.basename(input_path)}")

        original_size = self.get_file_size(input_path)
        print(f"  原始大小: {original_size / 1024:.1f} KB")

        if not self.verify_gif(input_path):
            return False

        if original_size <= self.target_size_bytes:
            shutil.copy2(input_path, output_path)
            print(f"  ✓ 檔案已符合大小要求，直接複製")
            return True

        if not self.test_gifsicle_basic(input_path):
            print(f"  ✗ gifsicle 無法處理此檔案，可能檔案損壞")
            return False

        compression_methods = [
            ("像素尺寸方法", self.compress_gif_simple),
            ("縮放參數方法", self.compress_gif)
        ]

        for method_name, compress_func in compression_methods:
            print(f"  使用{method_name}...")
            min_percent = 10
            max_percent = 100
            best_result = None
            temp_file = os.path.join(self.temp_dir, f"temp_{os.path.basename(input_path)}")

            for attempt in range(max_attempts):
                current_percent = (min_percent + max_percent) // 2
                success = compress_func(input_path, temp_file, current_percent)

                if success and os.path.exists(temp_file):
                    compressed_size = self.get_file_size(temp_file)
                    print(f"    嘗試 {current_percent}%: {compressed_size / 1024:.1f} KB")

                    if compressed_size <= self.target_size_bytes:
                        if best_result and os.path.exists(best_result[0]):
                            os.remove(best_result[0])
                        best_temp = os.path.join(self.temp_dir, f"best_{os.path.basename(input_path)}")
                        shutil.copy2(temp_file, best_temp)
                        best_result = (best_temp, compressed_size, current_percent)
                        min_percent = current_percent + 1
                        if min_percent > max_percent:
                            break
                    else:
                        max_percent = current_percent - 1
                        if min_percent > max_percent:
                            break
                else:
                    print(f"    壓縮失敗於 {current_percent}%")
                    max_percent = current_percent - 1
                    if min_percent > max_percent:
                        break

            if best_result:
                shutil.copy2(best_result[0], output_path)
                print(f"  ✓ 壓縮完成: {best_result[2]}% -> {best_result[1] / 1024:.1f} KB")
                os.remove(best_result[0])
                return True

        print(f"  ✗ 無法壓縮到目標大小 (所有方法都失敗)")
        return False

    def process_directory(self, input_dir="."):
        """處理目錄中的所有 GIF 檔案"""
        if not self.check_gifsicle():
            return False

        abs_input_dir = os.path.abspath(input_dir)
        print(f"搜尋目錄: {abs_input_dir}")
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)

        gif_files = list(Path(input_dir).glob("*.gif"))
        if not gif_files:
            print("找不到任何 GIF 檔案")
            print(f"請確認 GIF 檔案位於: {abs_input_dir}")
            print("或使用: python gif_compressor.py [目標大小KB] [輸入目錄]")
            return False

        print(f"找到 {len(gif_files)} 個 GIF 檔案")
        print(f"目標大小: {self.target_size_bytes / 1024} KB")
        print(f"輸出目錄: {self.output_dir}")
        print("-" * 50)

        success_count = 0
        for gif_file in gif_files:
            output_path = os.path.join(self.output_dir, gif_file.name)
            if self.find_optimal_compression(str(gif_file), output_path):
                success_count += 1
            print()

        shutil.rmtree(self.temp_dir, ignore_errors=True)
        print("-" * 50)
        print(f"處理完成: {success_count}/{len(gif_files)} 個檔案成功壓縮")

        final_output_dir = os.path.abspath(self.output_dir)
        print(f"✅ 所有壓縮檔案已儲存至: {final_output_dir}")

        return True

def main():
    print("=== 智能 GIF 壓縮工具 ===")
    print("使用 gifsicle 進行高品質壓縮")
    print()

    target_kb = 256
    # 使用 .exe 所在目錄作為預設輸入資料夾
    exe_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    input_dir = exe_dir

    if len(sys.argv) > 1:
        try:
            target_kb = int(sys.argv[1])
        except ValueError:
            print("無效的目標大小，使用預設 256KB")

    if len(sys.argv) > 2:
        input_dir = sys.argv[2]
        if not os.path.exists(input_dir):
            print(f"目錄不存在: {input_dir}")
            return

    print(f"目標大小: {target_kb} KB")
    compressor = GifCompressor(target_size_kb=target_kb)
    compressor.process_directory(input_dir)

if __name__ == "__main__":
    main()
