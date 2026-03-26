# 微信公众号自动发布技能 - 贡献指南

感谢你考虑为这个项目做出贡献！🎉

## 🤝 如何贡献

### 报告Bug
如果你发现了bug，请创建一个Issue并包含：
- 详细的描述
- 复现步骤
- 预期行为
- 实际行为
- 截图（如果适用）

### 建议新功能
如果你有新功能的想法，请创建一个Issue并包含：
- 功能描述
- 使用场景
- 可能的实现方式

### 提交代码

1. **Fork仓库**
   ```bash
   git clone https://github.com/your-username/wechat-publisher-pro.git
   ```

2. **创建分支**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **进行更改**
   - 遵循现有代码风格
   - 添加必要的注释
   - 更新相关文档

4. **测试更改**
   ```bash
   python -m pytest tests/
   ```

5. **提交更改**
   ```bash
   git commit -m "Add amazing feature"
   git push origin feature/amazing-feature
   ```

6. **创建Pull Request**
   - 清晰描述更改内容
   - 关联相关Issue
   - 等待审核

## 📝 代码规范

### Python代码
- 遵循PEP 8规范
- 使用有意义的变量名
- 添加必要的注释
- 保持函数简洁（单一职责）

### 文档
- 使用Markdown格式
- 保持文档更新
- 添加示例代码

### 提交信息
- 使用清晰的提交信息
- 使用现在时态（"Add feature"而非"Added feature"）
- 第一行不超过50个字符

## 🧪 测试

### 运行测试
```bash
python -m pytest tests/
```

### 测试覆盖率
```bash
python -m pytest --cov=scripts tests/
```

## 📚 文档

### 更新文档
如果你更改了功能，请更新：
- README.md
- SKILL.md
- CHANGELOG.md
- 相关代码注释

## ⚠️ 注意事项

### 安全
- **不要提交敏感信息**
- 不要提交API密钥
- 不要提交个人信息
- 使用.env.example而非.env

### 兼容性
- 确保Python 3.8+兼容
- 测试不同操作系统
- 保持向后兼容

## 📮 联系方式

- Issue: [GitHub Issues](https://github.com/your-username/wechat-publisher-pro/issues)
- Email: your-email@example.com

---

再次感谢你的贡献！🦞
