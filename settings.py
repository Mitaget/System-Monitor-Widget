import json
import os

CONFIG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "config.json"
)

# По умолчанию прозрачность ВЫКЛЮЧЕНА (transparent_bg: False)
DEFAULT_CONFIG = {
    "always_on_top": True,
    "transparent_bg": False,
    "opacity": 1.0,
    "accent_color": "#3B82F6",
    "bg_color": "#121212",
    "show_cpu_temp": True,
    "show_gpu": True,
    "show_disk": True,
}


def load_settings():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
                # Дополняем недостающие ключи дефолтными
                for k, v in DEFAULT_CONFIG.items():
                    config.setdefault(k, v)
                return config
        except Exception as e:
            print(f"Ошибка чтения настроек: {e}")
    return DEFAULT_CONFIG.copy()


def save_settings(config):
    try:
        if os.path.exists(CONFIG_FILE):
            os.chmod(CONFIG_FILE, 0o666)

        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Ошибка сохранения настроек: {e}")