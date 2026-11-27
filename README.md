# Linux Command Helper

> 面向 Linux 初学者的命令快速查询助手 —— 用自然语言描述你想做的事，立刻得到对应的命令、参数说明和使用示例。

[![Skill](https://img.shields.io/badge/Skill-linux--command--helper-blue)]()
[![Version](https://img.shields.io/badge/version-1.0.0-green)]()
[![License](https://img.shields.io/badge/license-MIT-lightgrey)]()

---

## 目录

- [解决什么问题](#解决什么问题)
- [核心特性](#核心特性)
- [目录结构](#目录结构)
- [环境要求](#环境要求)
- [快速开始（命令行直接使用）](#快速开始命令行直接使用)
- [安装到 Agent](#安装到-agent)
  - [CodeArts Agent](#codearts-agent)
  - [Claude Code](#claude-code)
  - [Cursor](#cursor)
  - [其他兼容 SKILL.md 的 Agent](#其他兼容-skillmd-的-agent)
  - [手动通用安装](#手动通用安装)
- [查询模式详解](#查询模式详解)
- [使用示例](#使用示例)
- [扩展命令库](#扩展命令库)
- [常见问题](#常见问题)
- [开源协议](#开源协议)

---

## 解决什么问题

很多初学者第一次面对 Linux 终端时会"犯懵"：

- 装好了系统，打开终端却不知道该敲什么命令；
- 知道"想干什么"，但不知道这件事对应哪个命令；
- 记得命令名，却忘了参数怎么写、有哪些常用选项；
- 不确定某个命令会不会误删数据、有没有安全风险。

**Linux Command Helper** 把"我该输入什么命令"这个问题，变成一句话的事：

> 你说：「怎么查看隐藏文件」
> 它答：`ls -a`，并给出语法、常用选项和安全提示。

---

## 核心特性

- **5 种查询模式**：意图查询、关键词搜索、分类浏览、命令详情、分类列表。
- **51 个常用命令**，覆盖 10 大分类：文件、目录、文本、系统、网络、权限、进程、软件包、磁盘、压缩解压。
- **中文意图理解**：内置中文 bigram 分词 + 停用词过滤 + 字段权重分级，支持口语化表达（如「把旧文件改个名字」→ `mv`）。
- **安全提示**：对 `rm`、`chmod -R`、`kill -9` 等危险命令内置警告，避免误操作。
- **零依赖**：纯 Python 标准库实现，无需安装任何第三方包、无需联网。
- **结构化数据**：命令库为 JSON 格式，可自由扩展。
- **跨 Agent 通用**：遵循 SKILL.md 标准，可安装到 CodeArts、Claude Code、Cursor 等支持 Skill 的 Agent。

---

## 目录结构

```text
linux-command-helper/
├── SKILL.md                        # Skill 入口定义（frontmatter + 工作流）
├── README.md                       # 本文件
├── scripts/
│   ├── search_command.py           # 查询脚本，支持 5 种查询模式
│   └── commands_db.json            # 命令数据库（51 个命令，10 个分类）
└── references/
    └── command-categories.md       # 命令分类体系速查参考
```

---

## 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.7+ | 仅使用标准库（`json` / `sys` / `os` / `argparse`） |
| 操作系统 | Linux / macOS / Windows(WSL) | 脚本本身跨平台，查询内容为 Linux 命令 |

无需 `pip install` 任何依赖，无需网络连接。

验证环境：

```bash
python3 --version
```

---

## 快速开始（命令行直接使用）

进入 Skill 目录后运行脚本：

```bash
cd linux-command-helper

# 1) 意图查询：描述你想做什么
python3 scripts/search_command.py intent "怎么查看隐藏文件"

# 2) 关键词搜索：用关键词找命令
python3 scripts/search_command.py search "压缩"

# 3) 分类浏览：按类别查看命令
python3 scripts/search_command.py category file

# 4) 命令详情：查看某个命令的完整用法
python3 scripts/search_command.py detail tar

# 5) 分类列表：总览所有分类
python3 scripts/search_command.py list
```

> 提示：脚本通过自身所在位置定位数据库，因此在任意工作目录下用绝对路径调用也能正常工作。

---

## 安装到 Agent

本 Skill 遵循 `SKILL.md` 标准。安装的核心动作是：**把整个 `linux-command-helper/` 目录放到目标 Agent 的 skills 目录下**，并确保目录根部直接包含 `SKILL.md`。

下面按不同 Agent 给出安装步骤。

### CodeArts Agent

CodeArts Agent 的全局 Skill 目录为 `~/.codeartsdoer/skills/`。

**方式一：克隆/复制目录（推荐）**

```bash
mkdir -p ~/.codeartsdoer/skills
cp -r linux-command-helper ~/.codeartsdoer/skills/
```

**方式二：从 ZIP 安装**

```bash
# 1) 打包（打包后的 zip 根目录必须直接包含 SKILL.md）
cd linux-command-helper
zip -r ../linux-command-helper.zip . -x "*.review/*"

# 2) 解压到全局 skills 目录
mkdir -p ~/.codeartsdoer/skills/linux-command-helper
unzip linux-command-helper.zip -d ~/.codeartsdoer/skills/linux-command-helper
```

验证安装：

```bash
ls ~/.codeartsdoer/skills/linux-command-helper/SKILL.md
```

安装成功后，在对话中直接说「Linux 命令怎么查」「查看文件列表用什么命令」即可自动触发。

### Claude Code

Claude Code 支持两处 skills 目录：

- **用户级（全局）**：`~/.claude/skills/`
- **项目级**：`<你的项目>/.claude/skills/`

```bash
# 安装为全局 Skill
mkdir -p ~/.claude/skills
cp -r linux-command-helper ~/.claude/skills/

# 或安装为某个项目的专属 Skill
mkdir -p /path/to/your-project/.claude/skills
cp -r linux-command-helper /path/to/your-project/.claude/skills/
```

重启 Claude Code 会话后，Skill 会被自动发现。

### Cursor

Cursor 的项目级规则目录为 `.cursor/`。将 Skill 放入项目的 skills 目录即可：

```bash
mkdir -p /path/to/your-project/.cursor/skills
cp -r linux-command-helper /path/to/your-project/.cursor/skills/
```

若你的 Cursor 版本使用的是规则（rules）体系，可将 `SKILL.md` 的内容作为一条规则参考引入；脚本目录保持一致即可正常调用。

### 其他兼容 SKILL.md 的 Agent

大多数支持 Skill / Agent 扩展的工具有两种情况，按目标 Agent 的文档确认目录后照做：

1. **有固定 skills 目录**（如 `~/.<agent>/skills/` 或 `<project>/.<agent>/skills/`）：
   ```bash
   mkdir -p <目标skills目录>
   cp -r linux-command-helper <目标skills目录>/
   ```

2. **支持从压缩包导入**：将目录打包为 zip（根目录直接含 `SKILL.md`）后，通过该 Agent 的导入功能上传。

### 手动通用安装

任何支持"读取目录内 SKILL.md"的 Agent，都可以用最朴素的方式安装：

```bash
# 1. 把项目复制到 Agent 能访问的任意路径
cp -r linux-command-helper /opt/skills/linux-command-helper

# 2. 在 Agent 配置中把它加入 skills 搜索路径（具体字段见对应 Agent 文档）
#    或直接把该目录软链到 Agent 的 skills 目录
ln -s /opt/skills/linux-command-helper ~/.<agent>/skills/linux-command-helper
```

**校验安装是否正确**：确认 `<skills目录>/linux-command-helper/SKILL.md` 存在，且 `scripts/`、`references/` 随之一起复制。

---

## 查询模式详解

| 模式 | 子命令 | 适用场景 | 示例 |
|------|--------|---------|------|
| 意图查询 | `intent` | 只知道想做什么，不知道命令 | `intent "把旧文件改个名字"` |
| 关键词搜索 | `search` | 已知关键词（支持多关键词 AND） | `search "复制 文件"` |
| 分类浏览 | `category` | 想按类别系统学习 | `category 文本处理` 或 `category text` |
| 命令详情 | `detail` | 知道命令名，想看完整用法 | `detail grep` |
| 分类列表 | `list` | 总览所有分类 | `list` |

**意图查询算法要点**（便于理解匹配结果）：

- 查询文本经中文 bigram 分词，并过滤「我想 / 怎么 / 一下」等停用词；
- 按字段权重打分：`intents` 意图短语 > `keywords` 关键词 > 命令名 > 描述 > 示例；
- 低于置信度阈值时不强行推荐，而是提示改用关键词或分类浏览，避免误导。

---

## 使用示例

### 示例 1：查看隐藏文件

```bash
python3 scripts/search_command.py intent "怎么查看隐藏文件"
```

输出（节选）：

```text
根据「怎么查看隐藏文件」找到以下相关命令:

  ls              - 列出目录内容，显示文件和子目录
  find            - 在目录树中搜索文件
  ...

推荐命令详情:
============================================================
  命令: ls
  分类: 文件操作
  语法: ls [选项] [目录]

  常用选项:
    -a                   显示所有文件，包括隐藏文件（以 . 开头）
    ...
```

### 示例 2：结束卡死的进程（带安全警告）

```bash
python3 scripts/search_command.py intent "结束无响应的进程"
```

会推荐 `kill`，并附带 ⚠ 警告：

> kill -9 会强制终止进程，进程无法执行清理操作，可能导致数据丢失。建议先尝试不加 -9 的正常终止方式。

### 示例 3：按分类学习文本处理命令

```bash
python3 scripts/search_command.py category 文本处理
```

返回 `cat / less / head / tail / grep / sed / awk / sort / uniq / wc / echo / xargs` 等命令。

---

## 扩展命令库

命令库是纯 JSON，新增命令只需在 `scripts/commands_db.json` 的 `commands` 数组中追加一条对象：

```json
{
  "name": "示例命令",
  "category": "file",
  "description": "一句话描述命令用途",
  "syntax": "命令 [选项] 参数",
  "options": [
    { "flag": "-x", "desc": "参数说明" }
  ],
  "examples": [
    { "cmd": "命令 -x foo", "desc": "示例说明" }
  ],
  "keywords": ["关键词1", "关键词2", "english-keyword"],
  "intents": ["用户可能怎么说这句话", "另一种口语表达"],
  "warning": "可选：危险操作提示"
}
```

字段说明：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 命令名，用于 `detail` 精确查询 |
| `category` | 是 | 归属分类，须为 `categories` 中的 key |
| `description` | 是 | 简短描述，出现在列表和搜索结果中 |
| `syntax` | 是 | 命令语法格式 |
| `options` | 否 | 常用选项列表 |
| `examples` | 否 | 用法示例列表 |
| `keywords` | 否 | 关键词，显著提升搜索/意图命中率 |
| `intents` | 否 | 口语化意图短语，是意图查询的核心字段 |
| `warning` | 否 | 危险命令安全警告，会在详情和列表中显示 ⚠ |

新增后无需改代码，脚本自动加载。建议同时补充 `intents` 的口语化表达，以获得最佳意图匹配效果。

---

## 常见问题

**Q：脚本提示"命令数据库文件不存在"？**
A：确认 `scripts/commands_db.json` 与 `search_command.py` 处于同一目录。脚本以自身位置定位数据库，移动脚本时请连同 JSON 一起移动。

**Q：意图查询没有找到命令？**
A：换用更短的关键词，或使用 `search` / `list` 走关键词或分类路径；也可以在数据库对应命令的 `intents` 中补充你常用的说法。

**Q：为什么推荐了不是我想要的命令？**
A：意图匹配基于关键词与短语权重。若结果偏差，可补充该命令的 `intents` 短语；你也可以直接 `detail <命令名>` 精确查询。

**Q：这个工具会替我执行命令吗？**
A：不会。它只负责**查询和展示**命令信息，绝不代执行，避免误操作风险。

**Q：apt 和 yum 该用哪个？**
A：取决于发行版。Debian/Ubuntu 用 `apt`，CentOS/RHEL/Fedora 用 `yum`（或 `dnf`）。Skill 中会提示这一差异。

---

## 开源协议

本项目采用 MIT License，可自由使用、修改与分发。

---

> 如果你也在学 Linux：不用背命令，先学会"问对问题"。愿这个 Skill 帮你的终端从"蒙蒙的"变成"有问必答"。