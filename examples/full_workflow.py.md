# 微信公众号自动发布完整流程示例

本示例演示如何使用wechat-publisher-pro技能完整发布一篇文章。

## 📝 准备工作

### 1. 配置环境变量

创建 `.env` 文件：

```bash
# 微信公众号配置
WECHAT_APPID=wx1234567890abcdef
WECHAT_SECRET=your_app_secret_here

# 智谱AI配置（封面生成）
ZHIPU_API_KEY=your_zhipu_api_key_here
```

### 2. 配置IP白名单

```bash
# 检查当前IP
curl https://api.ipify.org

# 添加到公众号白名单
公众号后台 → 开发 → 基本配置 → IP白名单
```

---

## 🚀 方式1：一键发布（推荐）

```python
from scripts.wechat_publisher import WeChatPublisher

# 初始化发布器
publisher = WeChatPublisher()

# 发布文章（自动生成封面+排版+发布）
result = publisher.publish(
    markdown_file="article.md",
    author="Your Name"
)

print(f"草稿ID: {result['draft_id']}")
print(f"预览: {result['preview_path']}")
```

**执行过程**：
```
[步骤1/5] 读取文章...
[OK] 标题: 测试文章

[步骤2/5] 生成封面...
[OK] 封面已生成: output/test_cover.png

[步骤3/5] 上传封面到微信...
[OK] 封面已上传，media_id: lwcV9jEbwrN_xxx

[步骤4/5] 排版文章...
[OK] 排版完成，预览: output/test_preview.html

[步骤5/5] 发布到微信...
[OK] 草稿创建成功！
     草稿ID: lwcV9jEbwrN_xxx

[SUCCESS] 发布完成！
```

---

## 🔧 方式2：分步执行

### 步骤1：生成封面

```python
from scripts.cover_generator_unified import UnifiedCoverGenerator

generator = UnifiedCoverGenerator()

# 自动选择（优先智谱AI > 本地）
cover_path = generator.generate(
    prompt="A tech cover for AI article",
    output_path="output/cover.png",
    provider="auto"
)

# 或指定提供商
# provider="zhipu"  # 智谱AI
# provider="gemini" # Gemini
# provider="local"  # 本地生成
```

### 步骤2：上传封面

```python
from scripts.wechat_upload_cover import upload_cover

media_id = upload_cover("output/cover.png")
print(f"media_id: {media_id}")
```

### 步骤3：排版文章

```python
from scripts.wechat_typesetter_enhanced import WeChatTypesetterEnhanced

# 读取Markdown
with open("article.md", "r", encoding="utf-8") as f:
    content = f.read()

# 排版（小红书格式）
typesetter = WeChatTypesetterEnhanced()
html = typesetter.format_xiaohongshu(content)

# 保存预览
typesetter.save_html(html, "output/preview.html")
```

### 步骤4：发布到微信

```python
from scripts.publish_enhanced_to_wechat import publish_to_wechat

draft_id = publish_to_wechat(
    title="文章标题",
    markdown_content=content,
    cover_media_id=media_id,
    author="Your Name"
)

print(f"草稿ID: {draft_id}")
```

---

## 📊 命令行使用

### 完整发布

```bash
python scripts/wechat_publisher.py article.md --author "Your Name"
```

### 分步发布

```bash
# 1. 生成封面
python scripts/cover_generator_unified.py

# 2. 上传封面
python scripts/wechat_upload_cover.py output/cover.png

# 3. 排版+发布
python scripts/publish_enhanced_to_wechat.py article.md --cover media_id_here
```

---

## 🎨 排版效果

### 小红书格式支持

**输入**（Markdown）：
```markdown
🎯 章节标题

❌ 旧方式：30分钟
✅ 新方式：5分钟

━━━━━━━━━━━━━━━━━━

💡 金句内容
```

**输出**（HTML）：
- 🎯 **章节标题**（26px加粗）
- ❌ 旧方式（红色）
- ✅ 新方式（绿色）
- 蓝色分割线
- 💡 金句区块（蓝底白字）

---

## ⚠️ 常见问题

### IP不在白名单

```bash
# 检查IP
curl https://api.ipify.org

# 更新白名单
公众号后台 → 开发 → 基本配置 → IP白名单
```

### 封面生成失败

```python
# 降级到本地生成
cover_path = generator.generate(
    prompt="A cover",
    output_path="cover.png",
    provider="local"  # 使用本地生成
)
```

### 排版内容为空

```python
# 使用增强版排版工具
from scripts.wechat_typesetter_enhanced import WeChatTypesetterEnhanced

typesetter = WeChatTypesetterEnhanced()
html = typesetter.format_xiaohongshu(content)

# 检查HTML长度
print(f"HTML长度: {len(html)}")
if len(html) < 1000:
    print("警告：HTML内容可能不完整")
```

---

## 📚 更多示例

- [小红书格式示例](./xiaohongshu_example.md)
- [标准Markdown示例](./standard_example.md)

---

**祝你使用愉快！** 🦞
