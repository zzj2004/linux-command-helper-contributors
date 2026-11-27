#!/usr/bin/env python3
"""
Linux 命令快速查询工具
帮助初学者根据自然语言意图快速找到对应的 Linux 命令

用法:
    python search_command.py intent "我想查看文件列表"
    python search_command.py search "压缩"
    python search_command.py category file
    python search_command.py detail ls
    python search_command.py list
"""

import json
import sys
import os
import argparse


# 通用词/停用词 - 这些词在匹配时权重降低，避免误匹配
STOP_WORDS = {
    "我想", "我要", "怎么", "怎样", "如何", "什么", "哪些", "帮我",
    "一下", "一个", "这个", "那个", "可以", "需要", "知道", "告诉",
    "请问", "能否", "能不能", "是不是", "有没有", "该", "应该",
    "the", "a", "an", "is", "are", "to", "of", "in", "on", "at",
}

# 中文分类名到标识的映射
CATEGORY_ALIAS = {
    "文件": "file", "文件操作": "file",
    "目录": "directory", "目录操作": "directory",
    "文本": "text", "文本处理": "text",
    "系统": "system", "系统管理": "system",
    "网络": "network", "网络操作": "network",
    "权限": "permission", "权限管理": "permission",
    "进程": "process", "进程管理": "process",
    "软件": "package", "包管理": "package", "软件包": "package", "软件包管理": "package",
    "磁盘": "disk", "磁盘管理": "disk",
    "压缩": "archive", "压缩解压": "archive",
}


def load_database():
    """加载命令数据库"""
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commands_db.json")
    try:
        with open(db_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"错误: 命令数据库文件不存在: {db_path}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"错误: 命令数据库格式错误: {e}", file=sys.stderr)
        sys.exit(1)


def tokenize_chinese(text):
    """对中文文本进行 bigram 分词，不依赖外部库"""
    tokens = set()
    # 按空格分词后的每个片段
    for segment in text.split():
        # 英文单词直接作为 token
        if segment.isascii():
            tokens.add(segment.lower())
            continue
        # 中文 bigram
        for i in range(len(segment) - 1):
            tokens.add(segment[i:i+2])
        # 单字也加入（用于短查询）
        if len(segment) == 1:
            tokens.add(segment)
    return tokens


def filter_stop_words(tokens):
    """过滤停用词"""
    return {t for t in tokens if t not in STOP_WORDS}


def compute_match_score(cmd, query_lower, query_tokens):
    """计算命令与查询的匹配分数"""
    score = 0

    # 1. intents 字段匹配（最高权重）
    for intent in cmd.get("intents", []):
        intent_lower = intent.lower()
        # 精确包含匹配
        if query_lower in intent_lower or intent_lower in query_lower:
            score += 15
        # token 匹配
        intent_tokens = tokenize_chinese(intent_lower)
        overlap = query_tokens & intent_tokens
        if overlap:
            score += len(overlap) * 4

    # 2. keywords 字段匹配（高权重）
    for kw in cmd.get("keywords", []):
        kw_lower = kw.lower()
        if query_lower in kw_lower or kw_lower in query_lower:
            score += 10
        kw_tokens = tokenize_chinese(kw_lower)
        overlap = query_tokens & kw_tokens
        if overlap:
            score += len(overlap) * 3

    # 3. 命令名匹配（中高权重）
    if query_lower in cmd["name"].lower():
        score += 8
    for token in query_tokens:
        if token in cmd["name"].lower():
            score += 2

    # 4. 描述匹配（中权重）
    desc_lower = cmd["description"].lower()
    if query_lower in desc_lower:
        score += 5
    desc_tokens = tokenize_chinese(desc_lower)
    overlap = query_tokens & desc_tokens
    if overlap:
        score += len(overlap) * 1

    # 5. 示例匹配（低权重）
    for ex in cmd.get("examples", []):
        ex_lower = (ex["cmd"] + " " + ex["desc"]).lower()
        if query_lower in ex_lower:
            score += 3
        ex_tokens = tokenize_chinese(ex_lower)
        overlap = query_tokens & ex_tokens
        if overlap:
            score += len(overlap) * 0.5

    return score


def format_command_brief(cmd):
    """格式化命令简要信息"""
    warning_mark = " ⚠" if cmd.get("warning") else ""
    return f"  {cmd['name']:<15} - {cmd['description']}{warning_mark}"


def format_command_detail(cmd, db):
    """格式化命令详细信息"""
    lines = []
    lines.append(f"{'=' * 60}")
    lines.append(f"  命令: {cmd['name']}")
    lines.append(f"  分类: {db['categories'].get(cmd['category'], cmd['category'])}")
    lines.append(f"  描述: {cmd['description']}")
    lines.append(f"  语法: {cmd['syntax']}")

    if cmd.get("warning"):
        lines.append(f"\n  ⚠ 安全警告: {cmd['warning']}")

    if cmd.get("options"):
        lines.append(f"\n  常用选项:")
        for opt in cmd["options"]:
            lines.append(f"    {opt['flag']:<20} {opt['desc']}")

    if cmd.get("examples"):
        lines.append(f"\n  示例:")
        for ex in cmd["examples"]:
            lines.append(f"    $ {ex['cmd']}")
            lines.append(f"      → {ex['desc']}")

    lines.append(f"{'=' * 60}")
    return "\n".join(lines)


def search_by_intent(db, query, min_score=3.0):
    """根据自然语言意图搜索命令，带低置信度保护"""
    query_lower = query.lower()
    query_tokens = filter_stop_words(tokenize_chinese(query_lower))
    results = []

    for cmd in db["commands"]:
        score = compute_match_score(cmd, query_lower, query_tokens)
        if score >= min_score:
            results.append((cmd, score))

    # 按匹配分数排序
    results.sort(key=lambda x: x[1], reverse=True)

    # 如果最高分也很低，视为无匹配
    if results and results[0][1] < min_score:
        return []

    return [r[0] for r in results]


def search_by_keyword(db, keyword):
    """按关键词搜索命令，支持多关键词（空格分隔，AND 逻辑）"""
    keywords = keyword.lower().split()
    results = []

    for cmd in db["commands"]:
        # 搜索所有文本字段
        searchable = " ".join([
            cmd["name"],
            cmd["description"],
            " ".join(cmd.get("keywords", [])),
            " ".join(cmd.get("intents", [])),
            " ".join([ex["cmd"] + " " + ex["desc"] for ex in cmd.get("examples", [])]),
            " ".join([opt["flag"] + " " + opt["desc"] for opt in cmd.get("options", [])])
        ]).lower()

        # 所有关键词都必须匹配（AND 逻辑）
        if all(kw in searchable for kw in keywords):
            results.append(cmd)

    return results


def resolve_category(db, category_input):
    """解析分类输入，支持中文名和英文标识"""
    # 先尝试精确匹配英文标识
    if category_input in db["categories"]:
        return category_input
    # 尝试中文别名
    if category_input in CATEGORY_ALIAS:
        return CATEGORY_ALIAS[category_input]
    # 尝试模糊匹配中文分类名
    for key, val in db["categories"].items():
        if category_input in val or val in category_input:
            return key
    return category_input


def list_by_category(db, category):
    """按分类列出命令"""
    results = []
    for cmd in db["commands"]:
        if cmd["category"] == category:
            results.append(cmd)
    return results


def get_command_detail(db, name):
    """获取指定命令的详细信息"""
    name_lower = name.lower()
    for cmd in db["commands"]:
        if cmd["name"].lower() == name_lower:
            return cmd
    return None


def cmd_intent(args):
    """处理意图查询"""
    db = load_database()
    query = " ".join(args.query)
    results = search_by_intent(db, query)

    if not results:
        print(f"未找到与「{query}」相关的命令。")
        print("建议:")
        print("  - 尝试用更简单的关键词，如: 文件、搜索、压缩")
        print("  - 使用 search 命令按关键词搜索: python search_command.py search \"关键词\"")
        print("  - 使用 list 命令浏览所有分类: python search_command.py list")
        return

    print(f"\n根据「{query}」找到以下相关命令:\n")
    for cmd in results[:5]:
        print(format_command_brief(cmd))

    # 自动展示最佳结果的详情
    best = results[0]
    print(f"\n推荐命令详情:\n")
    print(format_command_detail(best, db))

    if len(results) > 1:
        print(f"\n其他相关命令: ", end="")
        print(", ".join([c["name"] for c in results[1:5]]))
        print(f"使用 detail <命令名> 查看其他命令的详细用法")


def cmd_search(args):
    """处理关键词搜索"""
    db = load_database()
    keyword = " ".join(args.keyword)
    results = search_by_keyword(db, keyword)

    if not results:
        print(f"未找到包含「{keyword}」的命令。")
        print("提示: 多关键词搜索使用空格分隔，如: search \"复制 文件\"")
        return

    print(f"\n搜索「{keyword}」的结果 ({len(results)} 个命令):\n")
    for cmd in results:
        print(format_command_brief(cmd))

    print(f"\n提示: 使用 detail <命令名> 查看详细用法和示例")


def cmd_category(args):
    """处理分类查询，支持中文分类名"""
    db = load_database()
    category_input = args.name
    category = resolve_category(db, category_input)
    results = list_by_category(db, category)

    if not results:
        cat_name = db["categories"].get(category, category)
        print(f"分类「{cat_name}」下暂无命令。")
        print(f"\n可用分类:")
        for key, val in db["categories"].items():
            count = len([c for c in db["commands"] if c["category"] == key])
            print(f"  {key:<15} {val} ({count} 个命令)")
        return

    cat_name = db["categories"].get(category, category)
    print(f"\n分类: {cat_name} ({len(results)} 个命令)\n")
    for cmd in results:
        print(format_command_brief(cmd))

    print(f"\n提示: 使用 detail <命令名> 查看详细用法和示例")


def cmd_detail(args):
    """处理命令详情查询"""
    db = load_database()
    name = args.name
    cmd = get_command_detail(db, name)

    if not cmd:
        print(f"未找到命令「{name}」。")
        # 尝试搜索相似命令
        results = search_by_keyword(db, name)
        if results:
            print(f"\n你是否想找:")
            for c in results[:3]:
                print(format_command_brief(c))
        return

    print(format_command_detail(cmd, db))


def cmd_list(args):
    """列出所有分类"""
    db = load_database()
    print(f"\nLinux 命令分类一览:\n")
    for key, val in db["categories"].items():
        count = len([c for c in db["commands"] if c["category"] == key])
        print(f"  {key:<15} {val} ({count} 个命令)")

    print(f"\n用法:")
    print(f"  python search_command.py category <分类名>  # 查看该分类下的命令（支持中文）")
    print(f"  python search_command.py intent \"描述\"     # 按意图查询")
    print(f"  python search_command.py search \"关键词\"   # 按关键词搜索（支持多关键词）")
    print(f"  python search_command.py detail <命令名>   # 查看命令详情")


def main():
    parser = argparse.ArgumentParser(
        description="Linux 命令快速查询工具 - 帮助初学者找到所需命令",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s intent "我想查看文件列表"
  %(prog)s intent "怎么查看隐藏文件"
  %(prog)s search "压缩"
  %(prog)s search "复制 文件"
  %(prog)s category file
  %(prog)s category 文本处理
  %(prog)s detail ls
  %(prog)s list
        """
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # intent 子命令
    p_intent = subparsers.add_parser("intent", help="根据自然语言意图查询命令")
    p_intent.add_argument("query", nargs="+", help="意图描述，如: 查看文件列表")

    # search 子命令
    p_search = subparsers.add_parser("search", help="按关键词搜索命令（支持多关键词）")
    p_search.add_argument("keyword", nargs="+", help="搜索关键词，多关键词用空格分隔")

    # category 子命令
    p_category = subparsers.add_parser("category", help="按分类浏览命令（支持中文分类名）")
    p_category.add_argument("name", help="分类名，如: file, 文本处理, network")

    # detail 子命令
    p_detail = subparsers.add_parser("detail", help="查看命令详细用法")
    p_detail.add_argument("name", help="命令名，如: ls, grep, tar")

    # list 子命令
    subparsers.add_parser("list", help="列出所有命令分类")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    handlers = {
        "intent": cmd_intent,
        "search": cmd_search,
        "category": cmd_category,
        "detail": cmd_detail,
        "list": cmd_list,
    }

    handler = handlers.get(args.command)
    if handler:
        handler(args)


if __name__ == "__main__":
    main()
