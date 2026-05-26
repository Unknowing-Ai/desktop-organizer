import yaml
from pathlib import Path

DEFAULT_CONFIG: dict = {
    "archive_dir": "D:\\桌面归档",
    "desktop_dir": "C:\\Users\\wangmenglin\\Desktop",
    "project_keywords": {
        "ROK": ["ROK", "rok", "万国", "GCC", "千丝", "阿语"],
        "战火勋章": ["战火", "勋章", "ZHX"],
        "万龙": ["万龙", "WL"],
        "帕萌": ["帕萌", "PM"],
    },
    "app_categories": {
        "游戏": ["炉石传说", "TapTap", "Rise of Kingdoms", "W3Game", "洗壳王国", "拉斯维加斯"],
        "工作工具": ["FineBI", "iSlide", "影刀", "Cursor", "Adobe", "代号Space", "Comet"],
        "社交通讯": ["微信", "Telegram", "飞连", "Alibaba Cloud"],
        "系统工具": ["UU加速器", "坚果云", "向日葵", "MuMu", "PotPlayer", "远光"],
    },
    "system_whitelist": ["此电脑", "网络", "回收站", "控制面板", "desktop.ini"],
}


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        return {}
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def save_config(config: dict, config_path: Path) -> None:
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, default_flow_style=False)


def get_config(config_path: Path) -> dict:
    loaded = load_config(config_path)
    merged = {**DEFAULT_CONFIG}
    merged.update(loaded)
    return merged
