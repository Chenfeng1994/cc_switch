#!/usr/bin/env python3
"""
Claude LLM API 切换工具

用于快速切换 Claude 使用的 LLM API 配置。
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path


CONFIG_DIR = os.path.expanduser("~/.claude_switch")
DEFAULT_CONFIG_PATH = os.path.join(CONFIG_DIR, "models.json")
SETTINGS_PATH = os.path.expanduser("~/.claude/settings.json")
SENSITIVE_KEYS = ["AUTH_TOKEN", "TOKEN", "PASSWORD", "SECRET", "KEY"]


def is_sensitive_key(key: str) -> bool:
    """检查键名是否包含敏感信息"""
    key_upper = key.upper()
    return any(s in key_upper for s in SENSITIVE_KEYS)


def load_config(config_path: str) -> dict:
    """加载模型配置文件"""
    path = Path(config_path)
    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"错误: 配置文件格式错误: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"错误: 读取配置文件失败: {e}", file=sys.stderr)
        sys.exit(1)


def save_config(config_path: str, data: dict) -> None:
    """保存模型配置文件"""
    path = Path(config_path)

    # 确保目录存在
    path.parent.mkdir(parents=True, exist_ok=True)

    # 备份原文件
    if path.exists():
        backup_path = Path(str(path) + ".bak")
        shutil.copy2(path, backup_path)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        # 写入失败，尝试恢复备份
        backup_path = Path(str(path) + ".bak")
        if backup_path.exists():
            shutil.copy2(backup_path, path)
        print(f"错误: 写入配置文件失败: {e}", file=sys.stderr)
        sys.exit(1)


def load_settings(settings_path: str) -> dict:
    """加载settings.json文件"""
    path = Path(settings_path)
    if not path.exists():
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"错误: settings.json格式错误: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"错误: 读取settings.json失败: {e}", file=sys.stderr)
        sys.exit(1)


def save_settings(settings_path: str, data: dict) -> None:
    """保存settings.json文件"""
    path = Path(settings_path)

    # 确保目录存在
    path.parent.mkdir(parents=True, exist_ok=True)

    # 备份原文件
    if path.exists():
        backup_path = Path(str(path) + ".bak")
        shutil.copy2(path, backup_path)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        # 写入失败，尝试恢复备份
        backup_path = Path(str(path) + ".bak")
        if backup_path.exists():
            shutil.copy2(backup_path, path)
        print(f"错误: 写入settings.json失败: {e}", file=sys.stderr)
        sys.exit(1)


def prompt_input(prompt_text: str, default: str = None, required: bool = True) -> str:
    """交互式输入提示"""
    if default:
        prompt_str = f"{prompt_text} [{default}]: "
    else:
        prompt_str = f"{prompt_text}: "

    while True:
        try:
            value = input(prompt_str).strip()
            if not value:
                if default:
                    return default
                if not required:
                    return ""
                print("此项为必填项，请重新输入")
                continue
            return value
        except EOFError:
            print("\n输入已取消", file=sys.stderr)
            sys.exit(1)


def list_available_llms(config_path: str) -> None:
    """列出配置文件中所有可用的LLM配置"""
    config = load_config(config_path)

    if not config:
        print("配置文件中没有定义任何LLM配置", file=sys.stderr)
        print("使用 'claude-switch add' 添加新配置", file=sys.stderr)
        sys.exit(1)

    print("可用的LLM配置:")
    for name in config.keys():
        print(f"  - {name}")


def switch_llm(llm_name: str, config_path: str) -> None:
    """切换LLM配置"""
    # 1. 加载配置文件
    config = load_config(config_path)

    if not config:
        print("错误: 配置文件不存在或为空", file=sys.stderr)
        print("使用 'claude-switch add' 添加新配置", file=sys.stderr)
        sys.exit(1)

    # 2. 检查配置中是否存在指定的名称
    if llm_name not in config:
        print(f"错误: 配置文件中不存在 '{llm_name}'", file=sys.stderr)
        print(f"可用配置: {', '.join(config.keys())}", file=sys.stderr)
        sys.exit(1)

    target_env = config[llm_name]

    # 3. 加载settings.json
    settings = load_settings(SETTINGS_PATH)

    # 确保env对象存在
    if "env" not in settings:
        settings["env"] = {}

    # 4. 替换env部分（覆盖同名键，保留其他键）
    settings["env"].update(target_env)

    # 5. 保存settings.json
    save_settings(SETTINGS_PATH, settings)

    # 6. 输出切换成功信息（不打印敏感信息）
    safe_env = {k: v for k, v in target_env.items() if not is_sensitive_key(k)}
    safe_keys = list(safe_env.keys())

    print(f"已切换到配置: {llm_name}")
    print(f"已更新的配置项: {', '.join(safe_keys) if safe_keys else '(无)'}")

    # 提示敏感信息已更新（不显示具体值）
    sensitive_count = sum(1 for k in target_env.keys() if is_sensitive_key(k))
    if sensitive_count > 0:
        print(f"已更新 {sensitive_count} 个敏感配置项")


def add_llm(name: str, url: str, api_key: str, model: str, config_path: str) -> None:
    """添加新的LLM配置"""
    # 交互式获取缺失的参数
    if name is None:
        name = prompt_input("请输入LLM配置名称", required=True)

    # 检查名称是否已存在
    config = load_config(config_path)
    if name in config:
        print(f"警告: 配置 '{name}' 已存在，将被覆盖", file=sys.stderr)

    if url is None:
        url = prompt_input("请输入ANTHROPIC_BASE_URL", required=True)

    if api_key is None:
        api_key = prompt_input("请输入ANTHROPIC_AUTH_TOKEN (API Key)", required=True)

    if model is None:
        model = prompt_input("请输入ANTHROPIC_MODEL", required=True)

    # 构建配置
    new_config = {
        "ANTHROPIC_BASE_URL": url,
        "ANTHROPIC_AUTH_TOKEN": api_key,
        "ANTHROPIC_MODEL": model,
        "ANTHROPIC_SMALL_FAST_MODEL": model,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": model,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": model,
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "API_TIMEOUT_MS": "3000000"
    }

    # 更新配置
    config[name] = new_config

    # 保存配置
    save_config(config_path, config)

    print(f"已添加配置: {name}")
    print(f"使用 'claude-switch --llm {name}' 切换到此配置")


def init_config() -> None:
    """初始化配置目录和文件"""
    config_dir = Path(CONFIG_DIR)
    config_path = Path(DEFAULT_CONFIG_PATH)

    # 创建目录
    if not config_dir.exists():
        config_dir.mkdir(parents=True)
        print(f"已创建目录: {config_dir}")
    else:
        print(f"目录已存在: {config_dir}")

    # 创建配置文件
    if not config_path.exists():
        initial_config = {}
        save_config(str(config_path), initial_config)
        print(f"已创建配置文件: {config_path}")
    else:
        print(f"配置文件已存在: {config_path}")

    print("\n初始化完成！")
    print("使用以下命令添加配置:")
    print("  claude-switch add --name <名称> --url <API地址> --api_key <密钥> --model <模型>")


def delete_llm(name: str, config_path: str) -> None:
    """删除指定的LLM配置"""
    config = load_config(config_path)

    if not config:
        print("错误: 配置文件为空，没有可删除的配置", file=sys.stderr)
        sys.exit(1)

    # 交互式获取名称
    if name is None:
        print("可用的LLM配置:")
        for n in config.keys():
            print(f"  - {n}")
        name = prompt_input("请输入要删除的LLM配置名称", required=True)

    if name not in config:
        print(f"错误: 配置 '{name}' 不存在", file=sys.stderr)
        print(f"可用配置: {', '.join(config.keys())}", file=sys.stderr)
        sys.exit(1)

    # 确认删除
    confirm = prompt_input(f"确认删除配置 '{name}'? (y/N)", default="n", required=False)
    if confirm.lower() != 'y':
        print("已取消删除")
        return

    # 删除配置
    del config[name]

    # 保存配置
    save_config(config_path, config)

    print(f"已删除配置: {name}")


def main():
    parser = argparse.ArgumentParser(
        description="Claude LLM API 切换工具 - 快速切换 Claude 使用的 LLM API 配置",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  claude-switch init                  初始化配置目录和文件
  claude-switch --llm minimax         切换到minimax配置
  claude-switch --llm                 列出所有可用配置
  claude-switch add --name zhipu      交互式添加zhipu配置
  claude-switch add --name zhipu --url https://open.bigmodel.cn/api/anthropic --api_key xxx --model glm-4
  claude-switch delete --name zhipu   删除zhipu配置
        """
    )

    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG_PATH,
        help=f"模型配置文件路径（默认为 {DEFAULT_CONFIG_PATH}）"
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # --llm 参数（切换或列出配置）
    parser.add_argument(
        "--llm",
        nargs="?",
        const=None,
        default=None,
        help="要切换的配置名称。不指定则列出所有可用配置"
    )

    # add 子命令
    add_parser = subparsers.add_parser("add", help="添加新的LLM配置")
    add_parser.add_argument("--name", help="LLM配置名称")
    add_parser.add_argument("--url", help="ANTHROPIC_BASE_URL")
    add_parser.add_argument("--api_key", help="ANTHROPIC_AUTH_TOKEN (API Key)")
    add_parser.add_argument("--model", help="ANTHROPIC_MODEL")

    # delete 子命令
    delete_parser = subparsers.add_parser("delete", help="删除LLM配置")
    delete_parser.add_argument("--name", help="要删除的LLM配置名称")

    # init 子命令
    subparsers.add_parser("init", help="初始化配置目录和文件")

    args = parser.parse_args()

    # 处理子命令
    if args.command == "init":
        init_config()
    elif args.command == "add":
        add_llm(args.name, args.url, args.api_key, args.model, args.config)
    elif args.command == "delete":
        delete_llm(args.name, args.config)
    elif args.llm is not None:
        switch_llm(args.llm, args.config)
    else:
        list_available_llms(args.config)


if __name__ == "__main__":
    main()
