import platform
import socket
import psutil

try:
    import pynvml
    pynvml.nvmlInit()
    HAS_NVIDIA = True
except Exception:
    HAS_NVIDIA = False


class HardwareMonitor:

    @staticmethod
    def get_cpu_usage():
        return psutil.cpu_percent()

    @staticmethod
    def get_cpu_freq():
        try:
            freq = psutil.cpu_freq()
            if freq:
                return round(freq.current / 1000, 2)
        except Exception:
            pass
        return None

    @staticmethod
    def get_ram_usage():
        return psutil.virtual_memory().percent

    @staticmethod
    def get_gpu_info():
        if HAS_NVIDIA:
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                return util.gpu, temp
            except Exception:
                pass
        return 0, None

    @staticmethod
    def get_all_disks_usage():
        """Возвращает процент загрузки для каждого найденного диска."""
        disks_data = {}
        try:
            for part in psutil.disk_partitions(all=False):
                if 'cdrom' in part.opts or not part.fstype:
                    continue
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    drive_letter = part.device.replace("\\", "").replace("/", "")
                    disks_data[drive_letter] = usage.percent
                except Exception:
                    continue
        except Exception:
            pass
        
        # Запасной вариант, если диски не считываются
        if not disks_data:
            try:
                disks_data["C:"] = psutil.disk_usage("C:\\").percent
            except Exception:
                pass

        return disks_data

    # --- ADVANCED СТАТИСТИКА ---

    @staticmethod
    def get_system_info():
        try:
            up_time_sec = psutil.time.time() - psutil.boot_time()
            hours, remainder = divmod(int(up_time_sec), 3600)
            minutes, seconds = divmod(remainder, 60)
            uptime_str = f"{hours}ч {minutes}м {seconds}с"
        except Exception:
            uptime_str = "N/A"

        try:
            host_name = socket.gethostname()
        except Exception:
            host_name = "N/A"

        return {
            "OS": f"{platform.system()} {platform.release()}",
            "Architecture": platform.architecture()[0],
            "Hostname": host_name,
            "Uptime": uptime_str
        }

    @staticmethod
    def get_advanced_cpu_info():
        info = {
            "Processor": platform.processor() or "Generic CPU",
            "Physical Cores": psutil.cpu_count(logical=False) or "N/A",
            "Logical Threads": psutil.cpu_count(logical=True) or "N/A"
        }
        try:
            freq = psutil.cpu_freq()
            if freq:
                info["Current Speed"] = f"{round(freq.current / 1000, 2)} GHz"
                info["Min Speed"] = f"{round(freq.min / 1000, 2)} GHz"
                info["Max Speed"] = f"{round(freq.max / 1000, 2)} GHz"
        except Exception:
            pass

        try:
            stats = psutil.cpu_stats()
            info["Context Switches"] = f"{stats.ctx_switches:,}"
            info["System Calls"] = f"{stats.syscalls:,}"
        except Exception:
            pass

        return info

    @staticmethod
    def get_advanced_ram_info():
        info = {}
        gb = 1024 ** 3
        try:
            ram = psutil.virtual_memory()
            info["Total RAM"] = f"{round(ram.total / gb, 2)} GB"
            info["Used RAM"] = f"{round(ram.used / gb, 2)} GB ({ram.percent}%)"
            info["Available RAM"] = f"{round(ram.available / gb, 2)} GB"
            if hasattr(ram, "cached"):
                info["Cached"] = f"{round(ram.cached / gb, 2)} GB"
        except Exception:
            info["RAM Status"] = "N/A"

        try:
            swap = psutil.swap_memory()
            info["Total Swap"] = f"{round(swap.total / gb, 2)} GB"
            info["Used Swap"] = f"{round(swap.used / gb, 2)} GB ({swap.percent}%)"
        except Exception:
            pass

        return info

    @staticmethod
    def get_advanced_gpu_info():
        info = {}
        if HAS_NVIDIA:
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                name = pynvml.nvmlDeviceGetName(handle)
                info["Model"] = name.decode("utf-8") if isinstance(name, bytes) else name

                memory = pynvml.nvmlDeviceGetMemoryInfo(handle)
                gb = 1024 ** 3
                info["VRAM Total"] = f"{round(memory.total / gb, 2)} GB"
                info["VRAM Used"] = f"{round(memory.used / gb, 2)} GB"

                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                info["GPU Core Load"] = f"{util.gpu}%"

                temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                info["Temperature"] = f"{temp} °C"
            except Exception:
                info["Status"] = "NVIDIA Driver details unavailable"
        else:
            info["Status"] = "Standard Graphics Adapter"
        return info

    @staticmethod
    def get_advanced_disks_info():
        disks = []
        try:
            for part in psutil.disk_partitions(all=False):
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                    gb = 1024 ** 3
                    disks.append({
                        "drive": part.device,
                        "fstype": part.fstype or "N/A",
                        "total": f"{round(usage.total / gb, 1)} GB",
                        "used": f"{round(usage.used / gb, 1)} GB",
                        "percent": f"{usage.percent}%"
                    })
                except Exception:
                    pass
        except Exception:
            pass
        return disks

    @staticmethod
    def get_advanced_network_info():
        try:
            net_io = psutil.net_io_counters()
            mb = 1024 ** 2
            return {
                "Total Sent": f"{round(net_io.bytes_sent / mb, 1)} MB",
                "Total Received": f"{round(net_io.bytes_recv / mb, 1)} MB",
                "Packets Sent": f"{net_io.packets_sent:,}",
                "Packets Recv": f"{net_io.packets_recv:,}"
            }
        except Exception:
            return {"Status": "N/A"}