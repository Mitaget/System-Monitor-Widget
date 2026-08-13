from tkinter import colorchooser
import customtkinter as ctk
from hardware import HardwareMonitor
from settings import load_settings, save_settings

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Уникальный цвет-ключ для 100% прозрачности Windows
TRANSPARENT_COLOR = "#000001"


class AdvancedWindow(ctk.CTkToplevel):
    """Окно подробной системной информации (в стиле HWiNFO)."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("HWiNFO / Deep System Details")
        self.geometry("460x600")
        self.attributes("-topmost", True)

        self._create_ui()

    def _create_ui(self):
        scroll = ctk.CTkScrollableFrame(
            self, label_text="DETAILED HARDWARE SPECIFICATIONS"
        )
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # 1. System Info
        self._add_section(scroll, "SYSTEM & OS")
        for k, v in HardwareMonitor.get_system_info().items():
            self._add_row(scroll, k, str(v))

        # 2. CPU Info
        self._add_section(scroll, "PROCESSOR (CPU)")
        for k, v in HardwareMonitor.get_advanced_cpu_info().items():
            self._add_row(scroll, k, str(v))

        # 3. RAM Info
        self._add_section(scroll, "MEMORY (RAM & SWAP)")
        for k, v in HardwareMonitor.get_advanced_ram_info().items():
            self._add_row(scroll, k, str(v))

        # 4. GPU Info
        self._add_section(scroll, "GRAPHICS (GPU)")
        for k, v in HardwareMonitor.get_advanced_gpu_info().items():
            self._add_row(scroll, k, str(v))

        # 5. DISKS Info
        self._add_section(scroll, "STORAGE (DISKS & PARTITIONS)")
        for disk in HardwareMonitor.get_advanced_disks_info():
            lbl = f"Drive {disk['drive']} ({disk['fstype']})"
            val = f"{disk['used']} / {disk['total']} ({disk['percent']})"
            self._add_row(scroll, lbl, val)

        # 6. Network Info
        self._add_section(scroll, "NETWORK TRAFFIC")
        for k, v in HardwareMonitor.get_advanced_network_info().items():
            self._add_row(scroll, k, str(v))

    def _add_section(self, parent, title):
        ctk.CTkLabel(
            parent,
            text=f"\n--- {title} ---",
            font=("Consolas", 12, "bold"),
            text_color="#3B82F6",
        ).pack(anchor="w", pady=(8, 2))

    def _add_row(self, parent, label, value):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=1)
        ctk.CTkLabel(
            frame, text=label, font=("Consolas", 11), text_color="#A1A1AA"
        ).pack(side="left")
        ctk.CTkLabel(
            frame,
            text=value,
            font=("Consolas", 11, "bold"),
            wraplength=220,
            justify="right",
        ).pack(side="right")


class SettingsWindow(ctk.CTkToplevel):
    """Окно настроек виджета."""

    def __init__(
        self, parent, config, on_save_callback, open_advanced_callback
    ):
        super().__init__(parent)
        self.title("Настройки виджета")
        self.geometry("360x580")
        self.attributes("-topmost", True)

        self.config = config
        self.on_save_callback = on_save_callback
        self.open_advanced_callback = open_advanced_callback

        self._create_ui()

    def _create_ui(self):
        # 1. Включение/выключение прозрачного фона
        self.var_transparent_bg = ctk.BooleanVar(
            value=self.config.get("transparent_bg", False)
        )
        chk_trans = ctk.CTkCheckBox(
            self,
            text="Убрать фон (Прозрачный фон)",
            variable=self.var_transparent_bg,
            command=self._on_change,
            font=("Consolas", 12, "bold"),
            text_color="#3B82F6",
        )
        chk_trans.pack(anchor="w", padx=20, pady=(20, 10))

        # 2. Общая прозрачность окна
        ctk.CTkLabel(self, text="Прозрачность тёмного фона:").pack(
            pady=(5, 0), anchor="w", padx=20
        )
        self.slider_opacity = ctk.CTkSlider(
            self,
            from_=0.2,
            to=1.0,
            number_of_steps=16,
            command=self._on_change,
        )
        self.slider_opacity.set(self.config.get("opacity", 1.0))
        self.slider_opacity.pack(fill="x", padx=20, pady=5)

        # 3. Выбор RGB цвета для полосок
        ctk.CTkLabel(self, text="RGB Цвет индикаторов:").pack(
            pady=(10, 0), anchor="w", padx=20
        )
        self.color_preview = ctk.CTkButton(
            self,
            text="Выбрать RGB цвет 🎨",
            fg_color=self.config.get("accent_color", "#3B82F6"),
            hover_color=self.config.get("accent_color", "#3B82F6"),
            command=self._pick_rgb_color,
        )
        self.color_preview.pack(fill="x", padx=20, pady=5)

        # 4. Переключатели отображения
        self.var_cpu_temp = ctk.BooleanVar(
            value=self.config.get("show_cpu_temp", True)
        )
        self.var_gpu = ctk.BooleanVar(value=self.config.get("show_gpu", True))
        self.var_disk = ctk.BooleanVar(
            value=self.config.get("show_disk", True)
        )

        ctk.CTkCheckBox(
            self,
            text="Показывать частоту CPU (GHz)",
            variable=self.var_cpu_temp,
            command=self._on_change,
        ).pack(anchor="w", padx=20, pady=8)

        ctk.CTkCheckBox(
            self,
            text="Мониторинг GPU",
            variable=self.var_gpu,
            command=self._on_change,
        ).pack(anchor="w", padx=20, pady=8)

        ctk.CTkCheckBox(
            self,
            text="Загрузка дисков",
            variable=self.var_disk,
            command=self._on_change,
        ).pack(anchor="w", padx=20, pady=8)

        # 5. Кнопка Advanced
        ctk.CTkButton(
            self,
            text="📊 ADVANCED HARDWARE INFO",
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=("Consolas", 12, "bold"),
            command=self.open_advanced_callback,
        ).pack(fill="x", padx=20, pady=(20, 10))

    def _pick_rgb_color(self):
        color_code = colorchooser.askcolor(title="Выберите RGB Цвет")[1]
        if color_code:
            self.config["accent_color"] = color_code
            self.color_preview.configure(
                fg_color=color_code, hover_color=color_code
            )
            self._on_change()

    def _on_change(self, *args):
        self.config["transparent_bg"] = self.var_transparent_bg.get()
        self.config["opacity"] = self.slider_opacity.get()
        self.config["show_cpu_temp"] = self.var_cpu_temp.get()
        self.config["show_gpu"] = self.var_gpu.get()
        self.config["show_disk"] = self.var_disk.get()

        save_settings(self.config)
        self.on_save_callback()


class SystemMonitorApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.config = load_settings()

        self.title("System Monitor")
        self.resizable(True, True)
        self.minsize(180, 120)

        self.wm_attributes("-topmost", self.config.get("always_on_top", True))

        self._offset_x = 0
        self._offset_y = 0

        self.bind("<Button-3>", lambda e: self.open_settings())

        self.settings_window = None
        self.advanced_window = None

        self.frames = {}
        self.labels = {}
        self.bars = {}
        self.disk_keys = []

        self._create_widgets()

        # Стартовый размер задаем ТОЛЬКО при запуске
        self.geometry(self._calculate_window_size())

        self.apply_settings()
        self._update_metrics()

    def _create_widgets(self):
        # Отключаем рамочки через border_width=0 и corner_radius=0 без недопустимых параметров
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, border_width=0)
        self.main_frame.pack(fill="both", expand=True, padx=0, pady=0)

        self.top_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.top_bar.pack(fill="x", padx=8, pady=(5, 2))

        title_lbl = ctk.CTkLabel(
            self.top_bar,
            text="MONITOR",
            font=("Consolas", 11, "bold"),
            text_color="#AAAAAA",
        )
        title_lbl.pack(side="left")

        self.btn_settings = ctk.CTkButton(
            self.top_bar,
            text="⚙ Настройки",
            width=80,
            height=22,
            font=("Consolas", 10, "bold"),
            fg_color="#222222",
            hover_color="#333333",
            command=self.open_settings,
        )
        self.btn_settings.pack(side="right")

        self.top_bar.bind("<Button-1>", self._start_drag)
        self.top_bar.bind("<B1-Motion>", self._drag)
        title_lbl.bind("<Button-1>", self._start_drag)
        title_lbl.bind("<B1-Motion>", self._drag)

        # Базовые индикаторы
        self._add_metric_row("cpu", "CPU")
        self._add_metric_row("ram", "RAM")
        self._add_metric_row("gpu", "GPU")

        # Динамические индикаторы для всех дисков
        disks_data = HardwareMonitor.get_all_disks_usage()
        self.disk_keys = list(disks_data.keys())

        for disk in self.disk_keys:
            key = f"disk_{disk}"
            clean_disk_name = disk.rstrip(":")
            self._add_metric_row(key, f"DISK {clean_disk_name}")

    def _add_metric_row(self, key, label_text):
        row_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")

        lbl = ctk.CTkLabel(
            row_frame,
            text=f"{label_text}: 0%",
            font=("Consolas", 12, "bold"),
            anchor="w",
        )
        lbl.pack(fill="x", padx=12, pady=(2, 0))

        bar = ctk.CTkProgressBar(
            row_frame,
            height=6,
            progress_color=self.config.get("accent_color", "#3B82F6"),
        )
        bar.pack(fill="x", padx=12, pady=(0, 2))
        bar.set(0)

        for widget in (row_frame, lbl):
            widget.bind("<Button-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._drag)
            widget.bind("<Button-3>", lambda e: self.open_settings())

        self.frames[key] = row_frame
        self.labels[key] = lbl
        self.bars[key] = bar

    def apply_settings(self):
        """Переключение фона и цвета элементов без задевания рамок и размеров."""
        if self.config.get("transparent_bg", False):
            # 100% прозрачный фон
            self.configure(fg_color=TRANSPARENT_COLOR)
            self.wm_attributes("-transparentcolor", TRANSPARENT_COLOR)
            self.main_frame.configure(
                fg_color=TRANSPARENT_COLOR, border_width=0
            )
            self.attributes("-alpha", 1.0)
            self.btn_settings.configure(
                fg_color="#1E293B", hover_color="#334155"
            )
        else:
            # Стандартный тёмный фон
            self.wm_attributes("-transparentcolor", "")
            bg = self.config.get("bg_color", "#121212")
            self.configure(fg_color=bg)
            self.main_frame.configure(fg_color=bg, border_width=0)
            self.attributes("-alpha", self.config.get("opacity", 1.0))
            self.btn_settings.configure(
                fg_color="#222222", hover_color="#333333"
            )

        # Видимость элементов
        self.frames["cpu"].pack(fill="x", pady=1)
        self.frames["ram"].pack(fill="x", pady=1)

        if self.config.get("show_gpu", True):
            self.frames["gpu"].pack(fill="x", pady=1)
        else:
            self.frames["gpu"].pack_forget()

        for disk in self.disk_keys:
            key = f"disk_{disk}"
            if self.config.get("show_disk", True):
                self.frames[key].pack(fill="x", pady=1)
            else:
                self.frames[key].pack_forget()

        # Цвет прогресс-баров
        accent = self.config.get("accent_color", "#3B82F6")
        for bar in self.bars.values():
            bar.configure(progress_color=accent)

    def _calculate_window_size(self):
        base_height = 55
        visible_disks = (
            len(self.disk_keys) if self.config.get("show_disk", True) else 0
        )
        visible_rows = (
            2 + int(self.config.get("show_gpu", True)) + visible_disks
        )
        return f"260x{base_height + visible_rows * 40}"

    def open_settings(self):
        if self.settings_window is None or not self.settings_window.winfo_exists():
            self.settings_window = SettingsWindow(
                self, self.config, self.apply_settings, self.open_advanced
            )

    def open_advanced(self):
        if self.advanced_window is None or not self.advanced_window.winfo_exists():
            self.advanced_window = AdvancedWindow(self)

    def _start_drag(self, event):
        self._offset_x = event.x
        self._offset_y = event.y

    def _drag(self, event):
        x = self.winfo_x() + (event.x - self._offset_x)
        y = self.winfo_y() + (event.y - self._offset_y)
        self.geometry(f"+{x}+{y}")

    def _update_metrics(self):
        # CPU
        cpu_val = HardwareMonitor.get_cpu_usage()
        cpu_freq = (
            HardwareMonitor.get_cpu_freq()
            if self.config.get("show_cpu_temp", True)
            else None
        )

        cpu_text = f"CPU: {cpu_val}%" + (
            f" ({cpu_freq} GHz)" if cpu_freq else ""
        )
        self.labels["cpu"].configure(text=cpu_text)
        self.bars["cpu"].set(cpu_val / 100.0)

        # RAM
        ram_val = HardwareMonitor.get_ram_usage()
        self.labels["ram"].configure(text=f"RAM: {ram_val}%")
        self.bars["ram"].set(ram_val / 100.0)

        # GPU
        if self.config.get("show_gpu", True):
            gpu_val, gpu_temp = HardwareMonitor.get_gpu_info()
            gpu_text = f"GPU: {gpu_val}%" + (
                f" ({gpu_temp}°C)" if gpu_temp else ""
            )
            self.labels["gpu"].configure(text=gpu_text)
            self.bars["gpu"].set(gpu_val / 100.0)

        # DISKS
        if self.config.get("show_disk", True):
            disks_data = HardwareMonitor.get_all_disks_usage()
            for disk, val in disks_data.items():
                key = f"disk_{disk}"
                clean_disk_name = disk.rstrip(":")
                if key in self.labels:
                    self.labels[key].configure(
                        text=f"DISK {clean_disk_name}: {val}%"
                    )
                    self.bars[key].set(val / 100.0)

        self.after(1000, self._update_metrics)


if __name__ == "__main__":
    app = SystemMonitorApp()
    app.mainloop()