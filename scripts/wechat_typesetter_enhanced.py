#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号专业排版工具（增强版）
支持小红书emoji格式
"""

import re
from pathlib import Path
from typing import Dict, List

class WeChatTypesetterEnhanced:
    """增强版排版器 - 支持小红书格式"""
    
    def __init__(self):
        self.theme_color = "#0044FF"
        self.font_family = "'Times New Roman', serif"
    
    def format_xiaohongshu(self, content: str) -> str:
        """
        专门处理小红书格式
        - 识别emoji标题
        - 保留emoji
        - 生成丰富组件
        """
        lines = content.split('\n')
        
        # 提取标题
        title = ""
        for line in lines:
            if line.startswith('# '):
                title = line[2:].strip()
                break
        
        # 生成HTML组件
        components = []
        
        # 1. 头部Banner
        components.append(self._create_header())
        
        # 2. 标题区
        components.append(self._create_title_section(title))
        
        # 3. 分割线
        components.append(self._create_divider())
        
        # 4. 内容区（逐段处理）
        current_para = []
        para_type = "normal"  # normal/highlight/list/emoji-title
        
        for line in lines:
            line = line.strip()
            
            # 跳过标题和图片
            if line.startswith('# ') or line.startswith('!['):
                continue
            
            # 空行 - 结束段落
            if not line:
                if current_para:
                    para_html = self._create_paragraph(current_para, para_type)
                    components.append(para_html)
                    current_para = []
                    para_type = "normal"
                continue
            
            # 识别特殊段落类型
            if '━━━━' in line:
                # 分割线
                if current_para:
                    para_html = self._create_paragraph(current_para, para_type)
                    components.append(para_html)
                    current_para = []
                components.append(self._create_divider())
                para_type = "normal"
            elif re.match(r'^[🎯💡🚀💰📊🔧📚🌟💬🏷️📌🔄✅❌🤖🔥📈💪🎉💡]+', line) and len(line) < 50:
                # Emoji标题
                if current_para:
                    para_html = self._create_paragraph(current_para, para_type)
                    components.append(para_html)
                    current_para = []
                para_type = "emoji-title"
                current_para.append(line)
            elif line.startswith('✅') or line.startswith('❌'):
                # 对比列表
                if para_type != "list":
                    if current_para:
                        para_html = self._create_paragraph(current_para, para_type)
                        components.append(para_html)
                    current_para = []
                    para_type = "list"
                current_para.append(line)
            elif '**' in line:
                # 高亮段落
                para_type = "highlight"
                current_para.append(line)
            else:
                current_para.append(line)
        
        # 处理最后一段
        if current_para:
            para_html = self._create_paragraph(current_para, para_type)
            components.append(para_html)
        
        # 5. END标记
        components.append(self._create_end())
        
        # 组合完整HTML
        html_content = '\n'.join(components)
        
        # 包装在预览外壳
        return self._wrap_html(html_content)
    
    def _create_header(self) -> str:
        return '''<section style="background-color: #0044FF; padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px;">
  <span style="color: #FFFFFF; font-size: 16px; font-weight: 700; font-family: 'Times New Roman', serif; letter-spacing: 1px;">2026</span>
  <span style="color: #FFFFFF; font-size: 11px; font-weight: 400; font-family: 'Times New Roman', serif; letter-spacing: 3px; text-transform: uppercase;">AI DEVELOPMENT</span>
</section>'''
    
    def _create_title_section(self, title: str) -> str:
        return f'''<section style="padding: 0 24px; margin-bottom: 16px;">
  <p style="margin: 0 0 12px 0; padding: 0;">
    <span style="font-size: 14px; color: #0044FF; font-weight: 600; letter-spacing: 2px; font-family: 'Times New Roman', serif;">原创文章</span>
  </p>
  <p style="margin: 0 0 12px 0; padding: 0;">
    <span style="font-size: 32px; font-weight: 900; color: #000000; letter-spacing: -1px; line-height: 38.4px; font-family: 'Times New Roman', serif;">{title}</span>
  </p>
</section>'''
    
    def _create_divider(self) -> str:
        return '<section style="height: 4px; background-color: #0044FF; margin: 24px 24px;"></section>'
    
    def _create_paragraph(self, lines: List[str], para_type: str) -> str:
        """根据类型创建不同样式的段落"""
        
        if para_type == "emoji-title":
            # Emoji章节标题
            text = lines[0]
            return f'''<section style="padding: 40px 24px 0;">
  <p style="margin: 0 0 24px 0; padding: 0;">
    <span style="font-size: 26px; font-weight: 800; color: #000000; letter-spacing: -0.5px; line-height: 1.4; font-family: 'Times New Roman', serif;">{text}</span>
  </p>
</section>'''
        
        elif para_type == "list":
            # 对比列表
            items = []
            for line in lines:
                if line.startswith('✅'):
                    items.append(f'<p style="margin: 0 0 8px 0; padding: 0; line-height: 1.75; font-size: 15px; color: #28A745; font-family: \'Times New Roman\', serif;">{line}</p>')
                elif line.startswith('❌'):
                    items.append(f'<p style="margin: 0 0 8px 0; padding: 0; line-height: 1.75; font-size: 15px; color: #DC3545; font-family: \'Times New Roman\', serif;">{line}</p>')
                else:
                    items.append(f'<p style="margin: 0 0 8px 0; padding: 0; line-height: 1.75; font-size: 15px; color: #1A1A1A; font-family: \'Times New Roman\', serif;">{line}</p>')
            
            items_html = '\n'.join(items)
            return f'''<section style="padding: 0 24px 28px; line-height: 24px;">
{items_html}
</section>'''
        
        elif para_type == "highlight":
            # 高亮段落（金句区块）
            text = '<br>'.join(lines)
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong style="color: #0044FF;">\1</strong>', text)
            return f'''<section style="background-color: #0044FF; padding: 20px 24px; margin: 0 24px 24px; border-radius: 4px;">
  <p style="margin: 0; padding: 0; line-height: 1.75; font-size: 16px; color: #FFFFFF; font-family: 'Times New Roman', serif; font-weight: 600;">
{text}
  </p>
</section>'''
        
        else:
            # 普通段落
            text = '<br>'.join(lines)
            text = re.sub(r'\*\*(.+?)\*\*', r'<strong style="color: #0044FF;">\1</strong>', text)
            return f'''<section style="padding: 0 24px 28px; line-height: 24px;">
  <p style="margin: 0 0 16px 0; padding: 0; text-align: justify; line-height: 1.75; font-size: 15px; color: #1A1A1A; letter-spacing: 0.5px; font-family: 'Times New Roman', serif;">
{text}
  </p>
</section>'''
    
    def _create_end(self) -> str:
        return '''<section style="text-align: center; padding: 48px 24px; margin-top: 32px;">
  <p style="margin: 0; padding: 0;">
    <span style="font-size: 14px; color: #CCCCCC; font-weight: 400; letter-spacing: 4px; font-family: 'Times New Roman', serif;">— END —</span>
  </p>
</section>'''
    
    def _wrap_html(self, content: str) -> str:
        """包装HTML在外壳中"""
        return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>微信公众号排版预览</title>
<style>
  body {{ margin: 0; padding: 40px; background: #f5f5f5; }}
  .preview-wrapper {{
    max-width: 677px;
    margin: 0 auto;
    background: #fff;
    box-shadow: 0 2px 20px rgba(0,0,0,0.08);
  }}
  .tip {{ background: #fff3cd; padding: 12px; margin-bottom: 20px; border-radius: 4px; font-size: 14px; user-select: none; -webkit-user-select: none; max-width: 677px; margin: 0 auto 20px; }}
</style>
</head>
<body>
<div class="tip">选中下方内容 → 复制 → 粘贴到公众号编辑器</div>
<div class="preview-wrapper">

{content}

</div>
</body>
</html>'''
    
    def save_html(self, html: str, output_path: str) -> str:
        """保存HTML到文件"""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(html, encoding='utf-8')
        print(f"[OK] HTML已保存: {output_file}")
        return str(output_file)


if __name__ == "__main__":
    # 测试代码
    test_content = """
# 测试文章

🎯 第一章

❌ 旧方式：30分钟
✅ 新方式：5分钟

━━━━━━━━━━━━━━━━━━

💡 金句内容

**加粗文字**

普通段落
"""
    
    typesetter = WeChatTypesetterEnhanced()
    html = typesetter.format_xiaohongshu(test_content)
    typesetter.save_html(html, "output/test.html")
    print("测试完成！")
