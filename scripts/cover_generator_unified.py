#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一封面生成器
支持多种模型：智谱AI / Gemini / 本地生成
"""

import urllib.request
import json
import os
from pathlib import Path

class UnifiedCoverGenerator:
    def __init__(self):
        self.providers = {
            "zhipu": self._generate_with_zhipu,
            "gemini": self._generate_with_gemini,
            "local": self._generate_local
        }
    
    def generate(self, prompt: str, output_path: str = "cover.png", provider: str = "auto") -> str:
        """
        生成封面图片
        
        Args:
            prompt: 图片描述
            output_path: 输出路径
            provider: 提供商 (auto/zhipu/gemini/local)
        
        Returns:
            str: 图片路径或None
        """
        
        if provider == "auto":
            # 自动选择：优先智谱AI > 本地
            for p in ["zhipu", "local"]:
                result = self.providers[p](prompt, output_path)
                if result:
                    return result
            return None
        else:
            return self.providers[provider](prompt, output_path)
    
    def _generate_with_zhipu(self, prompt: str, output_path: str) -> str:
        """使用智谱AI CogView-3"""
        api_key = os.environ.get("ZHIPU_API_KEY", "")
        
        if not api_key:
            print("[WARN] ZHIPU_API_KEY未配置，跳过智谱AI")
            return None
        
        print(f"[INFO] 使用智谱AI CogView-3 生成...")
        
        try:
            request_data = {
                "model": "cogview-3",
                "prompt": prompt
            }
            
            request_body = json.dumps(request_data, ensure_ascii=False).encode('utf-8')
            
            req = urllib.request.Request(
                "https://open.bigmodel.cn/api/paas/v4/images/generations",
                data=request_body,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {api_key}'
                },
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=60) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if "data" in result and len(result["data"]) > 0:
                    image_url = result["data"][0]["url"]
                    print(f"[OK] 图片URL: {image_url}")
                    
                    # 下载图片
                    with urllib.request.urlopen(image_url, timeout=30) as img_response:
                        image_data = img_response.read()
                    
                    with open(output_path, 'wb') as f:
                        f.write(image_data)
                    
                    print(f"[OK] 智谱AI生成成功: {output_path}")
                    return output_path
                else:
                    print(f"[ERROR] 智谱AI生成失败: {result}")
                    return None
                    
        except Exception as e:
            print(f"[ERROR] 智谱AI生成失败: {e}")
            return None
    
    def _generate_with_gemini(self, prompt: str, output_path: str) -> str:
        """使用Gemini（占位符）"""
        api_key = os.environ.get("GOOGLE_API_KEY", "")
        
        if not api_key:
            print("[WARN] GOOGLE_API_KEY未配置，跳过Gemini")
            return None
        
        print(f"[INFO] Gemini生成功能待实现")
        return None
    
    def _generate_local(self, prompt: str, output_path: str) -> str:
        """使用PowerShell本地生成简单封面"""
        print(f"[INFO] 使用本地生成（PowerShell + .NET）...")
        
        try:
            import subprocess
            
            ps_script = f'''
Add-Type -AssemblyName System.Drawing

$width = 800
$height = 400
$bitmap = New-Object System.Drawing.Bitmap($width, $height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)

# 渐变背景
$brush = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
    (New-Object System.Drawing.Point(0, 0)),
    (New-Object System.Drawing.Point($width, $height)),
    [System.Drawing.Color]::FromArgb(64, 158, 255),
    [System.Drawing.Color]::FromArgb(102, 204, 255)
)
$graphics.FillRectangle($brush, 0, 0, $width, $height)

# 添加文字
$font = New-Object System.Drawing.Font("Microsoft YaHei", 20, [System.Drawing.FontStyle]::Bold)
$textBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::White)
$text = "Article Cover"
$textSize = $graphics.MeasureString($text, $font)
$textX = ($width - $textSize.Width) / 2
$textY = ($height - $textSize.Height) / 2
$graphics.DrawString($text, $font, $textBrush, $textX, $textY)

# 保存
$bitmap.Save("{output_path}", [System.Drawing.Imaging.ImageFormat]::Png)

$graphics.Dispose()
$bitmap.Dispose()
$brush.Dispose()
$font.Dispose()
$textBrush.Dispose()
'''
            
            result = subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                print(f"[OK] 本地生成成功: {output_path}")
                return output_path
            else:
                print(f"[ERROR] 本地生成失败: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"[ERROR] 本地生成失败: {e}")
            return None


if __name__ == "__main__":
    # 测试
    generator = UnifiedCoverGenerator()
    
    prompt = "A professional tech cover for AI article"
    output = generator.generate(prompt, "output/test_cover.png", provider="auto")
    
    if output:
        print(f"封面生成成功: {output}")
    else:
        print("封面生成失败")
