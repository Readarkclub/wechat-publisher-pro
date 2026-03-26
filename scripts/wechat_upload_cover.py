#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信封面图片上传工具
上传到永久素材库
"""

import urllib.request
import json
import os
from pathlib import Path

def get_access_token() -> str:
    """获取微信access_token"""
    appid = os.environ.get("WECHAT_APPID", "")
    secret = os.environ.get("WECHAT_SECRET", "")
    
    if not appid or not secret:
        raise ValueError("请配置环境变量: WECHAT_APPID 和 WECHAT_SECRET")
    
    url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={secret}"
    
    with urllib.request.urlopen(url, timeout=10) as response:
        result = json.loads(response.read().decode('utf-8'))
    
    if "access_token" in result:
        return result["access_token"]
    else:
        raise Exception(f"获取access_token失败: {result}")


def upload_cover(image_path: str) -> str:
    """
    上传封面图片到永久素材库
    
    Args:
        image_path: 图片路径
    
    Returns:
        str: media_id
    """
    print(f"[INFO] 正在上传封面: {image_path}")
    
    # 获取access_token
    token = get_access_token()
    print(f"[OK] access_token获取成功")
    
    # 上传到永久素材库
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"
    
    # 读取图片
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # 构建multipart/form-data请求
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    
    body = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="media"; filename="cover.png"\r\n'
        f'Content-Type: image/png\r\n\r\n'
    ).encode('utf-8')
    
    body += image_data
    body += f'\r\n--{boundary}--\r\n'.encode('utf-8')
    
    req = urllib.request.Request(
        url,
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
        method='POST'
    )
    
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.loads(response.read().decode('utf-8'))
    
    if "media_id" in result:
        media_id = result["media_id"]
        print(f"[OK] 封面图片上传成功！")
        print(f"     media_id: {media_id}")
        print(f"     url: {result.get('url', 'N/A')}")
        return media_id
    else:
        raise Exception(f"上传失败: {result}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        image_path = "output/cover.png"
    
    media_id = upload_cover(image_path)
    
    # 保存media_id到文件
    with open("output/media_id.txt", "w") as f:
        f.write(media_id)
    
    print(f"\n[SUCCESS] media_id已保存到: output/media_id.txt")
