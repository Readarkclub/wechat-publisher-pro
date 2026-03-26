# 微信公众号自动发布 - 故障排查指南

本文档帮助你解决使用过程中遇到的常见问题。

## 📋 目录

1. [IP白名单问题](#ip白名单问题)
2. [封面生成问题](#封面生成问题)
3. [排版问题](#排版问题)
4. [发布问题](#发布问题)
5. [API错误码](#api错误码)

---

## 🌐 IP白名单问题

### 问题：40164 - invalid ip

**错误信息**：
```json
{
  "errcode": 40164,
  "errmsg": "invalid ip xxx.xxx.xxx.xxx"
}
```

**原因**：
- 当前IP不在公众号白名单中
- IP地址会随网络环境变化

**解决方案**：

1. **检查当前IP**
   ```bash
   curl https://api.ipify.org
   # 或
   curl https://ifconfig.me
   ```

2. **更新白名单**
   - 登录公众号后台：https://mp.weixin.qq.com
   - 开发 → 基本配置 → IP白名单
   - 添加你的IP
   - 保存（可能需要管理员扫码确认）

3. **验证**
   ```bash
   # 重新运行发布
   python scripts/wechat_publisher.py article.md
   ```

**预防措施**：
- 定期检查IP（特别是移动网络）
- 使用固定IP的网络环境
- 记录当前IP到配置文件

---

## 🎨 封面生成问题

### 问题1：智谱AI生成失败

**错误信息**：
```
[ERROR] 智谱AI生成失败: HTTP Error 401
```

**原因**：
- API Key无效或过期
- 未配置ZHIPU_API_KEY环境变量

**解决方案**：

1. **检查环境变量**
   ```bash
   # Windows
   echo %ZHIPU_API_KEY%
   
   # Linux/Mac
   echo $ZHIPU_API_KEY
   ```

2. **配置API Key**
   ```bash
   # 方式1：.env文件
   echo "ZHIPU_API_KEY=your_key_here" >> .env
   
   # 方式2：环境变量
   export ZHIPU_API_KEY="your_key_here"
   ```

3. **降级到本地生成**
   ```python
   generator.generate(
       prompt="A cover",
       provider="local"  # 使用本地生成
   )
   ```

### 问题2：封面下载超时

**错误信息**：
```
[ERROR] 智谱AI生成失败: timed out
```

**原因**：
- 网络连接不稳定
- 智谱AI服务响应慢

**解决方案**：
1. 检查网络连接
2. 增加超时时间（修改脚本）
3. 重试

### 问题3：本地生成失败

**错误信息**：
```
[ERROR] 本地生成失败: PowerShell执行错误
```

**原因**：
- PowerShell执行策略限制
- .NET库不可用

**解决方案**：

1. **检查PowerShell**
   ```powershell
   Get-ExecutionPolicy
   # 如果是Restricted，则修改为RemoteSigned
   Set-ExecutionPolicy RemoteSigned
   ```

2. **使用智谱AI代替**
   ```python
   generator.generate(
       prompt="A cover",
       provider="zhipu"  # 使用智谱AI
   )
   ```

---

## 📝 排版问题

### 问题1：排版内容为空

**现象**：
- HTML文件只有外壳，没有内容
- HTML长度小于1000字节

**原因**：
- 文章格式不支持
- 读取了错误的文件

**解决方案**：

1. **使用增强版排版工具**
   ```python
   # ❌ 标准（不支持小红书）
   from scripts.wechat_typesetter import WeChatTypesetter
   
   # ✅ 增强版（支持小红书）
   from scripts.wechat_typesetter_enhanced import WeChatTypesetterEnhanced
   ```

2. **检查HTML内容**
   ```python
   html = typesetter.format_xiaohongshu(content)
   print(f"HTML长度: {len(html)}")
   if len(html) < 1000:
       print("警告：HTML内容可能不完整")
   ```

3. **检查文件路径**
   ```python
   # 确保文件存在
   import os
   if not os.path.exists("article.md"):
       print("文件不存在！")
   ```

### 问题2：Emoji丢失

**现象**：
- Emoji显示为方框或乱码
- Emoji被删除

**原因**：
- 编码问题
- 排版工具不支持

**解决方案**：

1. **使用增强版工具**
   ```python
   typesetter = WeChatTypesetterEnhanced()
   html = typesetter.format_xiaohongshu(content)
   ```

2. **检查文件编码**
   ```python
   # 确保使用UTF-8
   with open("article.md", "r", encoding="utf-8") as f:
       content = f.read()
   ```

---

## 🚀 发布问题

### 问题1：40007 - invalid media_id

**错误信息**：
```json
{
  "errcode": 40007,
  "errmsg": "invalid media_id"
}
```

**原因**：
- 使用了临时素材而非永久素材
- media_id已过期

**解决方案**：

1. **使用永久素材接口**
   ```python
   # ❌ 错误：临时素材
   url = "https://api.weixin.qq.com/cgi-bin/media/upload"
   
   # ✅ 正确：永久素材
   url = "https://api.weixin.qq.com/cgi-bin/material/add_material"
   ```

2. **重新上传封面**
   ```python
   from scripts.wechat_upload_cover import upload_cover
   media_id = upload_cover("cover.png")
   ```

### 问题2：45004 - description size out of limit

**错误信息**：
```json
{
  "errcode": 45004,
  "errmsg": "description size out of limit"
}
```

**原因**：
- 摘要超过80字

**解决方案**：

1. **自动截断**
   ```python
   digest = plain_text[:80] + '...' if len(plain_text) > 80 else plain_text
   ```

2. **手动指定摘要**
   ```python
   publish_to_wechat(
       title="标题",
       content=html,
       cover_media_id=media_id,
       digest="这是摘要，限制80字以内"  # 手动指定
   )
   ```

### 问题3：50002 - API限流

**错误信息**：
```json
{
  "errcode": 50002,
  "errmsg": "api minute-quota reach limit"
}
```

**原因**：
- 短时间内频繁调用API

**解决方案**：
1. 等待30-60分钟
2. 缓存access_token
3. 使用浏览器自动化（绕过API）

---

## 📊 API错误码速查

| 错误码 | 说明 | 解决方案 |
|--------|------|---------|
| 40164 | IP不在白名单 | 添加IP到白名单 |
| 40007 | 无效media_id | 使用永久素材 |
| 45004 | 摘要超长 | 限制80字以内 |
| 50002 | API限流 | 等待30-60分钟 |
| 40001 | 不合法的secret | 检查AppSecret |
| 40014 | 不合法的access_token | 重新获取token |
| 42001 | access_token超时 | 重新获取token |

---

## 🔍 调试技巧

### 启用调试日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 运行发布
publisher.publish("article.md")
```

### 检查中间结果

```python
# 1. 检查封面
cover_path = generator.generate(...)
print(f"封面存在: {os.path.exists(cover_path)}")
print(f"封面大小: {os.path.getsize(cover_path)} bytes")

# 2. 检查HTML
html = typesetter.format_xiaohongshu(content)
print(f"HTML长度: {len(html)}")
print(f"HTML预览:\n{html[:500]}")

# 3. 检查media_id
media_id = upload_cover(cover_path)
print(f"media_id: {media_id}")
```

### 分步测试

```python
# 1. 测试封面生成
python scripts/cover_generator_unified.py

# 2. 测试封面上传
python scripts/wechat_upload_cover.py output/cover.png

# 3. 测试排版
python scripts/wechat_typesetter_enhanced.py

# 4. 测试发布
python scripts/publish_enhanced_to_wechat.py article.md --cover media_id
```

---

## 📞 获取帮助

如果以上方法都无法解决问题：

1. **查看Issue**
   - GitHub Issues: https://github.com/your-username/wechat-publisher-pro/issues

2. **提交Issue**
   - 包含错误信息
   - 包含复现步骤
   - 包含环境信息

3. **联系维护者**
   - Email: your-email@example.com

---

**祝你使用顺利！** 🦞
