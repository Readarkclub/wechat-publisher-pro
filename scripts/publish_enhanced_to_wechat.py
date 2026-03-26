#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发布增强版排版到微信草稿箱
"""

import sys
import os
from pathlib import Path

# 添加scripts目录到路径
sys.path.insert(0, str(Path(__file__).parent))

import urllib.request
import json
from wechat_typesetter_enhanced import WeChatTypesetterEnhanced
from wechat_upload_cover import get_access_token


def publish_to_wechat(
    title: str,
    markdown_content: str,
    cover_media_id: str,
    author: str = "",
    digest: str = ""
) -> str:
    """
    发布文章到微信草稿箱
    
    Args:
        title: 文章标题
        markdown_content: Markdown内容
        cover_media_id: 封面图片media_id
        author: 作者
        digest: 摘要
    
    Returns:
        str: 草稿media_id
    """
    print("="*60)
    print("发布增强版排版到微信")
    print("="*60)
    
    # 1. 排版文章
    print("\n[1/3] 正在排版文章...")
    typesetter = WeChatTypesetterEnhanced()
    html = typesetter.format_xiaohongshu(markdown_content)
    
    # 提取内容部分（去掉外壳）
    content_start = html.find('<div class="preview-wrapper">')
    content_end = html.find('</div>', content_start + 100)
    content_html = html[content_start+28:content_end]
    
    # 保存预览
    output_path = "output/preview.html"
    typesetter.save_html(html, output_path)
    print(f"[OK] 排版完成，预览: {output_path}")
    
    # 2. 生成摘要
    if not digest:
        plain_text = markdown_content.replace('#', '').replace('*', '').replace('\n', ' ')
        digest = plain_text[:80] + '...' if len(plain_text) > 80 else plain_text
    
    # 3. 发布到微信
    print("\n[2/3] 正在发布到微信...")
    token = get_access_token()
    
    draft_data = {
        "articles": [{
            "title": title,
            "author": author,
            "digest": digest,
            "content": content_html,
            "content_source_url": "",
            "thumb_media_id": cover_media_id,
            "need_open_comment": 0,
            "only_fans_can_comment": 0
        }]
    }
    
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
    request_body = json.dumps(draft_data, ensure_ascii=False).encode('utf-8')
    
    req = urllib.request.Request(
        url,
        data=request_body,
        headers={'Content-Type': 'application/json'},
        method='POST'
    )
    
    with urllib.request.urlopen(req, timeout=10) as response:
        result = json.loads(response.read().decode('utf-8'))
    
    if "media_id" in result:
        draft_id = result["media_id"]
        print(f"[OK] 草稿创建成功！")
        print(f"     草稿ID: {draft_id}")
        return draft_id
    else:
        raise Exception(f"发布失败: {result}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="发布文章到微信草稿箱")
    parser.add_argument("markdown_file", help="Markdown文件路径")
    parser.add_argument("--title", help="文章标题（默认从文件提取）")
    parser.add_argument("--cover", required=True, help="封面图片media_id")
    parser.add_argument("--author", default="", help="作者")
    
    args = parser.parse_args()
    
    # 读取Markdown文件
    markdown_path = Path(args.markdown_file)
    if not markdown_path.exists():
        print(f"[ERROR] 文件不存在: {markdown_path}")
        return
    
    content = markdown_path.read_text(encoding='utf-8')
    
    # 提取标题
    title = args.title
    if not title:
        for line in content.split('\n'):
            if line.startswith('# '):
                title = line[2:].strip()
                break
    
    if not title:
        print("[ERROR] 无法提取标题，请使用--title参数指定")
        return
    
    # 发布
    draft_id = publish_to_wechat(
        title=title,
        markdown_content=content,
        cover_media_id=args.cover,
        author=args.author
    )
    
    print(f"\n{'='*60}")
    print(f"[SUCCESS] 发布完成！")
    print(f"   标题: {title}")
    print(f"   草稿ID: {draft_id}")
    print(f"{'='*60}")
    print(f"\n请在公众号后台查看: https://mp.weixin.qq.com")


if __name__ == "__main__":
    main()
