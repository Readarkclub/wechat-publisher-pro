#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号统一发布接口
自动生成封面 + 排版 + 发布
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from cover_generator_unified import UnifiedCoverGenerator
from wechat_upload_cover import upload_cover
from wechat_typesetter_enhanced import WeChatTypesetterEnhanced
from publish_enhanced_to_wechat import publish_to_wechat


class WeChatPublisher:
    """微信公众号统一发布器"""
    
    def __init__(self):
        self.cover_generator = UnifiedCoverGenerator()
        self.typesetter = WeChatTypesetterEnhanced()
    
    def publish(
        self,
        markdown_file: str,
        author: str = "",
        cover_prompt: str = None,
        template: str = "blue"
    ) -> dict:
        """
        完整发布流程
        
        Args:
            markdown_file: Markdown文件路径
            author: 作者
            cover_prompt: 封面生成提示词（可选）
            template: 模板类型（blue/dark）
        
        Returns:
            dict: 包含draft_id等信息
        """
        print("="*60)
        print("开始完整发布流程")
        print("="*60)
        
        # 1. 读取文章
        print("\n[步骤1/5] 读取文章...")
        md_path = Path(markdown_file)
        if not md_path.exists():
            raise FileNotFoundError(f"文件不存在: {markdown_file}")
        
        content = md_path.read_text(encoding='utf-8')
        
        # 提取标题
        title = ""
        for line in content.split('\n'):
            if line.startswith('# '):
                title = line[2:].strip()
                break
        
        if not title:
            raise ValueError("无法提取标题，请确保文章以'# 标题'开头")
        
        print(f"[OK] 标题: {title}")
        
        # 2. 生成封面
        print("\n[步骤2/5] 生成封面...")
        if not cover_prompt:
            # 自动生成提示词
            cover_prompt = f"A professional book cover for an article about {title}, modern tech style"
        
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        cover_path = str(output_dir / f"{md_path.stem}_cover.png")
        
        cover_result = self.cover_generator.generate(
            prompt=cover_prompt,
            output_path=cover_path,
            provider="auto"
        )
        
        if not cover_result:
            raise RuntimeError("封面生成失败")
        
        print(f"[OK] 封面已生成: {cover_path}")
        
        # 3. 上传封面
        print("\n[步骤3/5] 上传封面到微信...")
        media_id = upload_cover(cover_path)
        print(f"[OK] 封面已上传，media_id: {media_id}")
        
        # 4. 排版文章
        print("\n[步骤4/5] 排版文章...")
        html = self.typesetter.format_xiaohongshu(content)
        preview_path = str(output_dir / f"{md_path.stem}_preview.html")
        self.typesetter.save_html(html, preview_path)
        print(f"[OK] 排版完成，预览: {preview_path}")
        
        # 5. 发布到微信
        print("\n[步骤5/5] 发布到微信...")
        draft_id = publish_to_wechat(
            title=title,
            markdown_content=content,
            cover_media_id=media_id,
            author=author
        )
        
        result = {
            "draft_id": draft_id,
            "title": title,
            "cover_path": cover_path,
            "preview_path": preview_path,
            "media_id": media_id
        }
        
        print(f"\n{'='*60}")
        print(f"[SUCCESS] 发布完成！")
        print(f"{'='*60}")
        print(f"   标题: {title}")
        print(f"   草稿ID: {draft_id}")
        print(f"   封面: {cover_path}")
        print(f"   预览: {preview_path}")
        print(f"\n请在公众号后台查看: https://mp.weixin.qq.com")
        
        return result


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="微信公众号统一发布工具")
    parser.add_argument("markdown_file", help="Markdown文件路径")
    parser.add_argument("--author", default="", help="作者")
    parser.add_argument("--cover-prompt", help="封面生成提示词")
    parser.add_argument("--template", default="blue", help="模板类型（blue/dark）")
    
    args = parser.parse_args()
    
    publisher = WeChatPublisher()
    publisher.publish(
        markdown_file=args.markdown_file,
        author=args.author,
        cover_prompt=args.cover_prompt,
        template=args.template
    )


if __name__ == "__main__":
    main()
