---
name: linux-command-helper
description: |
  Linux 命令快速查询助手，帮助初学者根据自然语言意图快速找到对应的 Linux 命令。
  当用户不知道如何用命令行完成某个操作，或想学习某个命令的用法时触发。
  触发词：linux命令、命令查询、怎么用命令、终端命令、命令行帮助、command helper。
allowed-tools: Bash(python:*)
---

# Linux Command Helper

> 帮助 Linux 初学者快速查询和获取意图对应的命令。

## 职责

当用户表达了想完成某个操作但不知道用什么命令时，本 Skill 负责：
1. 理解用户的自然语言意图
2. 查询命令数据库，返回匹配的命令
3. 提供命令的语法、参数说明和使用示例

## 工作流

### 判断查询类型

根据用户输入判断查询模式：

| 用户输入特征 | 查询模式 | 示例 |
|-------------|---------|------|
| 描述想做什么 | intent（意图查询） | "我想查看文件列表" |
| 知道关键词 | search（关键词搜索） | "搜索压缩相关命令" |
| 想按类学习 | category（分类浏览） | "文件操作有哪些命令" |
| 想知道具体命令用法 | detail（命令详情） | "ls 命令怎么用" |
| 想总览 | list（分类列表） | "有哪些命令分类" |

### 执行查询

使用脚本执行对应查询：

```bash
# 意图查询 - 用户描述想做什么
python scripts/search_command.py intent "用户的意图描述"

# 关键词搜索 - 用户提供了关键词
python scripts/search_command.py search "关键词"

# 分类浏览 - 用户想按分类查看
python scripts/search_command.py category <分类名>

# 命令详情 - 用户想了解具体命令
python scripts/search_command.py detail <命令名>

# 分类列表 - 展示所有分类
python scripts/search_command.py list
```

### 补充说明

脚本返回结果后，根据用户水平补充以下信息：

1. **对初学者**：解释命令中每个部分的含义，说明为什么要这样写
2. **有警告的命令**（如 rm）：必须强调风险
3. **相关命令**：如果用户可能还需要其他相关命令，一并推荐
4. **实际场景**：结合用户的具体场景给出建议

## 资源导航

| 资源 | 路径 | 用途 |
|------|------|------|
| 查询脚本 | `scripts/search_command.py` | 命令查询入口，支持5种查询模式 |
| 命令数据库 | `scripts/commands_db.json` | 40+ 常用命令的结构化数据 |
| 分类参考 | `references/command-categories.md` | 命令分类体系说明 |

## 重要约束

- **不执行命令**：本 Skill 只查询和展示命令信息，不代替用户执行命令
- **危险命令警告**：遇到 rm、chmod -R、kill -9 等危险操作时，必须提示风险
- **发行版差异**：部分命令在不同发行版有差异（如 apt vs yum），需提示用户
- **不猜测**：如果数据库中没有匹配的命令，诚实告知用户，不要编造命令
