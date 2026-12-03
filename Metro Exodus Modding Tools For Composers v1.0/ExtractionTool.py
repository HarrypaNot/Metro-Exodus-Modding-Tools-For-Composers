import os
import sys
import json
import shutil
import tempfile
import threading
import subprocess
import queue
import importlib.util
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


MEx_MTFC_ET_NAME = "Metro Exodus Modding Tools For Composers - Extraction tool"
MEx_MTFC_ET_AUTHOR = "by HarrypaNot Production"
MEx_MTFC_ET_VERSION = "1.0"

MEx_MTFC_ET_CATALOG_SIGNATURE = "MEX_MTFC_ET_CATALOG_V1"

AUDIO_EXTENSIONS = {
    ".ogg", ".oga", ".wav", ".wave", ".flac", ".mp3",
    ".aac", ".m4a", ".wma", ".opus", ".aiff", ".aif",
    ".wem", ".bnk", ".fsb", ".xma", ".vba", ".mp2",
    ".ac3", ".at3", ".adx", ".hca", ".awb", ".pck",
}

DIRECT_PLAY_EXTENSIONS = {
    ".ogg", ".oga", ".wav", ".wave", ".flac", ".mp3",
    ".aac", ".m4a", ".wma", ".opus", ".aiff", ".aif",
    ".mp2", ".ac3",
}

TEXTURE_EXTENSIONS = {
    ".dds", ".tga", ".png", ".jpg", ".jpeg", ".bmp",
    ".tif", ".tiff", ".webp", ".tex", ".texture",
}

MODEL_EXTENSIONS = {
    ".mesh", ".model", ".obj", ".fbx", ".gltf", ".glb",
    ".dae", ".3ds", ".skel", ".skin",
}

SCRIPT_EXTENSIONS = {
    ".xml", ".lua", ".json", ".txt", ".cfg", ".ini",
    ".script", ".xsd", ".yaml", ".yml",
}

VIDEO_EXTENSIONS = {
    ".mp4", ".avi", ".mov", ".webm", ".bik", ".bk2",
    ".ogv", ".wmv", ".mkv",
}

CATEGORY_KEYS = (
    "audio",
    "textures",
    "models",
    "scripts",
    "video",
    "other",
)


THEMES = {
    "dark": {
        "root": "#111827",
        "panel": "#1B2638",
        "panel_alt": "#202D40",
        "input": "#263449",
        "input_text": "#E5EAF2",
        "text": "#E5EAF2",
        "muted": "#9AA9BD",
        "border": "#34445C",
        "accent": "#3478C9",
        "accent_hover": "#4389DC",
        "selection": "#285A91",
        "selection_text": "#FFFFFF",
        "tree": "#182437",
        "tree_alt": "#1D2A3E",
        "button": "#2A3A51",
        "button_hover": "#354A65",
        "disabled": "#68778B",
        "log": "#131E2E",
        "menu": "#1B2638",
    },
    "light": {
        "root": "#E9EDF3",
        "panel": "#F7F9FC",
        "panel_alt": "#EEF2F7",
        "input": "#FFFFFF",
        "input_text": "#202B3A",
        "text": "#202B3A",
        "muted": "#66758A",
        "border": "#CBD4E0",
        "accent": "#286DB5",
        "accent_hover": "#1F5E9F",
        "selection": "#C9DFF7",
        "selection_text": "#173B62",
        "tree": "#FFFFFF",
        "tree_alt": "#F3F6FA",
        "button": "#E1E8F1",
        "button_hover": "#D2DDEB",
        "disabled": "#929EAD",
        "log": "#FFFFFF",
        "menu": "#F7F9FC",
    },
}


def find_program(name):
    return shutil.which(name)


def get_attribute(obj, name, default=None):
    try:
        value = getattr(obj, name, default)

        if callable(value):
            value = value()

        return value

    except Exception:
        return default


def format_file_size(size):
    try:
        size = int(size)
    except (TypeError, ValueError):
        return "?"

    if size < 0:
        return "?"

    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size)

    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.2f} {unit}"

        value /= 1024

    return str(size)


def classify_resource(resource_path):
    normalized = str(resource_path).replace("\\", "/").lower()
    path = Path(normalized)
    extension = path.suffix.lower()

    parts = set(normalized.split("/"))

    if extension in AUDIO_EXTENSIONS:
        return "audio"

    if extension in TEXTURE_EXTENSIONS:
        return "textures"

    if extension in MODEL_EXTENSIONS:
        return "models"

    if extension in SCRIPT_EXTENSIONS:
        return "scripts"

    if extension in VIDEO_EXTENSIONS:
        return "video"

    audio_folders = {
        "sounds", "sound", "audio", "music",
        "soundtracks", "voices", "voice",
    }

    texture_folders = {
        "textures", "texture", "images", "materials",
    }

    model_folders = {
        "meshes", "mesh", "models", "model",
        "geometry",
    }

    script_folders = {
        "scripts", "script", "config", "configs",
        "configuration",
    }

    video_folders = {
        "video", "videos", "movies", "cinematics",
    }

    if parts & audio_folders:
        return "audio"

    if parts & texture_folders:
        return "textures"

    if parts & model_folders:
        return "models"

    if parts & script_folders:
        return "scripts"

    if parts & video_folders:
        return "video"

    return "other"


def safe_internal_path(internal_path):
    normalized = str(internal_path).replace("\\", "/")

    parts = []

    for part in normalized.split("/"):
        if not part or part in (".", ".."):
            continue

        part = part.replace(":", "_")
        parts.append(part)

    if not parts:
        return Path("unknown_resource")

    return Path(*parts)


def get_settings_directory():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA")

        if base:
            return Path(base) / "MEx_MTFC_ET"

    return Path.home() / ".config" / "MEx_MTFC_ET"


class MEx_MTFC_ET:

    def __init__(self, root):
        self.root = root

        self.settings_directory = get_settings_directory()
        self.settings_file = self.settings_directory / "settings.json"

        self.catalog_file = None

        saved_settings = self.load_settings()

        self.root.title(
            f"{MEx_MTFC_ET_NAME} {MEx_MTFC_ET_VERSION} {MEx_MTFC_ET_AUTHOR}"
        )

        self.root.geometry("1380x870")
        self.root.minsize(1050, 700)

        self.language = tk.StringVar(
            value=saved_settings.get("language", "en")
        )

        if self.language.get() not in ("ru", "en"):
            self.language.set("ru")

        self.theme = tk.StringVar(
            value=saved_settings.get("theme", "light")
        )

        if self.theme.get() not in THEMES:
            self.theme.set("dark")

        # Состояние панели путей.
        # По умолчанию панель открыта при первом запуске.

        self.paths_expanded = saved_settings.get(
            "paths_expanded",
            True
        )

        if not isinstance(self.paths_expanded, bool):
            self.paths_expanded = True

        # Папка экспорта по умолчанию располагается
        # рядом с основным Python-файлом программы.

        default_output_path = (
            Path(__file__).resolve().parent
            / "Exported_Resources"
        )

        # Папка экспорта всегда находится рядом со скриптом.
        # Старые сохранённые пути (в том числе Desktop) больше не используются.
        saved_output_path = str(default_output_path)

        self.game_path = tk.StringVar(
            value=saved_settings.get("game_path", "")
        )

        self.tools_path = tk.StringVar(
            value=saved_settings.get("tools_path", "")
        )

        self.ffmpeg_path = tk.StringVar(
            value=saved_settings.get(
                "ffmpeg_path",
                find_program("ffmpeg") or ""
            )
        )

        self.ffprobe_path = tk.StringVar(
            value=saved_settings.get(
                "ffprobe_path",
                find_program("ffprobe") or ""
            )
        )

        self.output_path = tk.StringVar(
            value=saved_output_path or str(default_output_path)
        )

        self.player_path = tk.StringVar(
            value=saved_settings.get(
                "player_path",
                self.find_default_player()
            )
        )

        # Создаём папку экспорта автоматически.

        try:
            Path(self.output_path.get()).mkdir(
                parents=True,
                exist_ok=True
            )
        except OSError:
            pass

        self.search_var = tk.StringVar()
        self.applied_search = ""

        self.sort_mode = "default"
        self.sort_display_var = tk.StringVar()

        self.resources = []
        self.scan_candidate_resources = []
        self.tree_resource_map = {}

        self.scan_queue = queue.Queue()

        self.scan_running = False
        self.export_running = False
        self.preview_running = False
        self.closing = False

        self.scan_archive_errors = 0

        self.scan_thread = None
        self.export_thread = None
        self.preview_thread = None

        self.preview_directory = (
            Path(tempfile.gettempdir())
            / "MEx_MTFC_ET"
            / "Previews"
        )

        self.session_preview_files = set()
        self.preview_files_lock = threading.Lock()

        self.cleanup_old_preview_cache()

        self.category_vars = {
            "audio": tk.BooleanVar(value=True),
            "textures": tk.BooleanVar(value=False),
            "models": tk.BooleanVar(value=False),
            "scripts": tk.BooleanVar(value=False),
            "video": tk.BooleanVar(value=False),
            "other": tk.BooleanVar(value=False),
        }

        self.show_all_var = tk.BooleanVar(value=False)

        self.texts = {
            "ru": {
                "paths": "Пути к файлам и папкам",
                "paths_show": "Показать пути",
                "paths_hide": "Свернуть пути",

                "game": "Папка игры Metro Exodus:",
                "tools": "Папка Cobalt Metro Mod Tools:",
                "ffmpeg": "FFmpeg:",
                "ffprobe": "FFprobe:",
                "output": "Папка экспорта:",
                "player": "Внешний аудиоплеер:",
                "browse": "Обзор...",
                "check": "Проверить пути",
                "scan": "Сканировать архивы",

                "search": "Поиск по названию или пути:",
                "search_button": "Найти",
                "filters": "Фильтры отображения ресурсов",

                "all": "Все ресурсы",
                "audio": "Аудио",
                "textures": "Текстуры",
                "models": "Модели",
                "scripts": "Скрипты",
                "video": "Видео",
                "other": "Прочее / неизвестные",

                "sort": "Сортировка:",
                "sort_default": "Стандартная",
                "sort_asc": "Размер: по возрастанию",
                "sort_desc": "Размер: по убыванию",

                "name": "Название",
                "path": "Внутренний путь",
                "category": "Категория",
                "archive": "Архив VFX",
                "package": "Пакет VFS",
                "size": "Размер",

                "log": "Журнал событий",
                "ready": "Готово к работе.",

                "select_game": "Выберите папку игры.",
                "select_tools": "Выберите папку Cobalt Metro Mod Tools.",
                "missing_parser": "Не найден файл metro_vfx.py в папке инструментов.",
                "paths_ok": "Основные пути проверены.",

                "scan_warning_title": "Подтверждение сканирования",

                "scan_warning": (
                    "Сканирование архивов Metro Exodus может занять "
                    "значительное время.\n\n"
                    "Операция может создавать нагрузку на процессор, "
                    "диск и оперативную память.\n\n"
                    "После успешного сканирования существующий каталог "
                    "ресурсов будет заменён новым.\n\n"
                    "Если хотя бы один архив не удастся прочитать, "
                    "предыдущий каталог останется доступен.\n\n"
                    "Начать сканирование?"
                ),

                "scan_started": "Начато сканирование архивов...",
                "scan_finished": "Сканирование завершено.",
                "scan_error": "Ошибка сканирования:",
                "archive_error": "Ошибка чтения архива:",
                "no_archives": "В папке игры не найдено файлов VFX.",

                "catalog_saved": "Каталог сохранён:",
                "catalog_loaded": "Каталог загружен:",
                "catalog_not_found": "Сохранённый каталог не найден.",
                "catalog_invalid": "Файл каталога имеет неизвестный формат.",
                "catalog_error": "Не удалось сохранить каталог:",

                "resources_found": "Всего найдено ресурсов:",
                "visible": "Отображается ресурсов:",
                "scan_progress": "Обработан архив:",

                "busy": "Дождитесь завершения текущей операции.",
                "language": "Язык:",
                "theme": "Тема:",
                "theme_dark": "Тёмная",
                "theme_light": "Светлая",
                "not_found": "Не найдено.",
                "no_selection": "Выберите папку игры и папку Cobalt Tools.",

                "export_selected": "Экспортировать выбранное",
                "select_visible": "Выбрать всё отображаемое",
                "clear_selection": "Снять выделение",

                "play": "Прослушать",
                "export_started": "Начат экспорт ресурсов...",
                "export_finished": "Экспорт завершён.",
                "export_error": "Ошибка экспорта:",
                "nothing_selected": "Сначала выберите ресурсы в таблице.",

                "exported_count": "Экспортировано файлов:",
                "export_location": "Папка с экспортированными ресурсами:",

                "not_audio": "Выбранный ресурс не распознан как аудио.",
                "preview_started": "Подготовка аудиофайла...",
                "preview_error": "Не удалось подготовить аудиофайл:",
                "player_missing": "Указанный аудиоплеер не найден.",
                "ffmpeg_missing": (
                    "Для преобразования этого аудиоформата нужен FFmpeg. "
                    "Укажите путь к FFmpeg."
                ),
                "probe_failed": "FFprobe не смог определить аудиоформат.",

                "export_busy": "Экспорт уже выполняется.",
                "preview_busy": "Подготовка аудио уже выполняется.",

                "context_play": "Прослушать",
                "context_export": "Экспортировать",
                "context_copy": "Копировать внутренний путь",

                "preview_ready": "Аудиофайл подготовлен:",
                "player_open_error": "Не удалось открыть аудиофайл:",

                "settings_saved": "Настройки сохранены.",
                "settings_error": "Не удалось сохранить настройки:",

                "scan_empty": "Новый каталог пуст. Проверьте папку игры.",
                "scan_incomplete": (
                    "Не все архивы удалось прочитать. "
                    "Старый каталог сохранён."
                ),
                "search_applied": "Поиск выполнен.",
                "search_enter": "Нажмите «Найти» или Enter.",
            },

            "en": {
                "paths": "File and folder paths",
                "paths_show": "Show paths",
                "paths_hide": "Collapse paths",

                "game": "Metro Exodus game folder:",
                "tools": "Cobalt Metro Mod Tools folder:",
                "ffmpeg": "FFmpeg:",
                "ffprobe": "FFprobe:",
                "output": "Export folder:",
                "player": "External audio player:",
                "browse": "Browse...",
                "check": "Check paths",
                "scan": "Scan archives",

                "search": "Search by name or path:",
                "search_button": "Search",
                "filters": "Resource display filters",

                "all": "All resources",
                "audio": "Audio",
                "textures": "Textures",
                "models": "Models",
                "scripts": "Scripts",
                "video": "Video",
                "other": "Other / unknown",

                "sort": "Sort:",
                "sort_default": "Default",
                "sort_asc": "Size: ascending",
                "sort_desc": "Size: descending",

                "name": "Name",
                "path": "Internal path",
                "category": "Category",
                "archive": "VFX archive",
                "package": "VFS package",
                "size": "Size",

                "log": "Event log",
                "ready": "Ready.",

                "select_game": "Select the game folder.",
                "select_tools": "Select the Cobalt Metro Mod Tools folder.",
                "missing_parser": "metro_vfx.py was not found in the tools folder.",
                "paths_ok": "Main paths checked.",

                "scan_warning_title": "Scan confirmation",

                "scan_warning": (
                    "Scanning Metro Exodus archives may take "
                    "a significant amount of time.\n\n"
                    "The operation may use CPU, disk and RAM resources.\n\n"
                    "After a successful scan, the existing resource "
                    "catalog will be replaced.\n\n"
                    "If any archive cannot be read, the previous "
                    "catalog will remain available.\n\n"
                    "Start scanning?"
                ),

                "scan_started": "Archive scanning started...",
                "scan_finished": "Scanning completed.",
                "scan_error": "Scanning error:",
                "archive_error": "Archive reading error:",
                "no_archives": "No VFX files found in the game folder.",

                "catalog_saved": "Catalog saved:",
                "catalog_loaded": "Catalog loaded:",
                "catalog_not_found": "Saved catalog not found.",
                "catalog_invalid": "The catalog file has an unknown format.",
                "catalog_error": "Could not save catalog:",

                "resources_found": "Total resources found:",
                "visible": "Resources displayed:",
                "scan_progress": "Processed archive:",

                "busy": "Wait until the current operation finishes.",
                "language": "Language:",
                "theme": "Theme:",
                "theme_dark": "Dark",
                "theme_light": "Light",
                "not_found": "Not found.",
                "no_selection": "Select the game folder and Cobalt Tools folder.",

                "export_selected": "Export selected",
                "select_visible": "Select all visible",
                "clear_selection": "Clear selection",

                "play": "Play",
                "export_started": "Resource export started...",
                "export_finished": "Export completed.",
                "export_error": "Export error:",
                "nothing_selected": "Select resources in the table first.",

                "exported_count": "Files exported:",
                "export_location": "Exported resources folder:",

                "not_audio": "The selected resource is not recognized as audio.",
                "preview_started": "Preparing audio file...",
                "preview_error": "Could not prepare audio file:",
                "player_missing": "The selected audio player was not found.",
                "ffmpeg_missing": (
                    "FFmpeg is required to convert this audio format. "
                    "Set the FFmpeg path."
                ),
                "probe_failed": "FFprobe could not identify the audio format.",

                "export_busy": "Export is already running.",
                "preview_busy": "Audio preparation is already running.",

                "context_play": "Play",
                "context_export": "Export",
                "context_copy": "Copy internal path",

                "preview_ready": "Audio file prepared:",
                "player_open_error": "Could not open audio file:",

                "settings_saved": "Settings saved.",
                "settings_error": "Could not save settings:",

                "scan_empty": "The new catalog is empty. Check the game folder.",
                "scan_incomplete": (
                    "Some archives could not be read. "
                    "The previous catalog has been preserved."
                ),
                "search_applied": "Search completed.",
                "search_enter": "Press Search or Enter.",
            },
        }

        self.apply_theme()

        self.build_ui()
        self.load_resource_catalog()

        self.root.after(100, self.process_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------------------------------------------------------
    # НАСТРОЙКИ
    # ---------------------------------------------------------

    def load_settings(self):
        if not self.settings_file.is_file():
            return {}

        try:
            with self.settings_file.open(
                "r",
                encoding="utf-8"
            ) as file:
                settings = json.load(file)

            if not isinstance(settings, dict):
                return {}

            return settings

        except Exception:
            return {}

    def save_settings(self):
        try:
            self.settings_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            settings = {
                "language": self.language.get(),
                "theme": self.theme.get(),
                "game_path": self.game_path.get(),
                "tools_path": self.tools_path.get(),
                "ffmpeg_path": self.ffmpeg_path.get(),
                "ffprobe_path": self.ffprobe_path.get(),
                "output_path": self.output_path.get(),
                "player_path": self.player_path.get(),
                "paths_expanded": self.paths_expanded,
            }

            temporary_file = self.settings_file.with_suffix(".tmp")

            with temporary_file.open(
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    settings,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(
                temporary_file,
                self.settings_file
            )

            if hasattr(self, "log_box"):
                self.log(self.t("settings_saved"))

        except Exception as error:
            if hasattr(self, "log_box"):
                self.log(
                    f"{self.t('settings_error')} {error}"
                )

    # ---------------------------------------------------------
    # ТЕМЫ
    # ---------------------------------------------------------

    def apply_theme(self):
        palette = THEMES[self.theme.get()]

        self.palette = palette

        style = ttk.Style(self.root)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.root.configure(
            background=palette["root"]
        )

        style.configure(
            ".",
            background=palette["root"],
            foreground=palette["text"],
            font=("Segoe UI", 9)
        )

        style.configure(
            "TFrame",
            background=palette["root"]
        )

        style.configure(
            "TLabel",
            background=palette["root"],
            foreground=palette["text"]
        )

        style.configure(
            "TLabelframe",
            background=palette["root"],
            foreground=palette["text"],
            bordercolor=palette["border"],
            relief="solid"
        )

        style.configure(
            "TLabelframe.Label",
            background=palette["root"],
            foreground=palette["text"],
            font=("Segoe UI", 9, "bold")
        )

        style.configure(
            "TButton",
            background=palette["button"],
            foreground=palette["text"],
            bordercolor=palette["border"],
            padding=(10, 5),
            relief="flat"
        )

        style.map(
            "TButton",
            background=[
                ("active", palette["button_hover"]),
                ("pressed", palette["accent"]),
                ("disabled", palette["panel_alt"]),
            ],
            foreground=[
                ("disabled", palette["disabled"]),
                ("pressed", "#FFFFFF"),
            ],
        )

        style.configure(
            "TEntry",
            fieldbackground=palette["input"],
            foreground=palette["input_text"],
            insertcolor=palette["text"],
            bordercolor=palette["border"],
            padding=5
        )

        style.configure(
            "TCombobox",
            fieldbackground=palette["input"],
            background=palette["button"],
            foreground=palette["input_text"],
            arrowcolor=palette["text"],
            bordercolor=palette["border"],
            padding=4
        )

        style.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", palette["input"]),
                ("disabled", palette["panel_alt"]),
            ],
            foreground=[
                ("readonly", palette["input_text"]),
                ("disabled", palette["disabled"]),
            ],
            selectbackground=[
                ("readonly", palette["selection"]),
            ],
            selectforeground=[
                ("readonly", palette["selection_text"]),
            ],
        )

        style.configure(
            "TCheckbutton",
            background=palette["root"],
            foreground=palette["text"],
            indicatorcolor=palette["input"],
            padding=3
        )

        style.map(
            "TCheckbutton",
            background=[
                ("active", palette["root"]),
            ],
            foreground=[
                ("disabled", palette["disabled"]),
            ],
            indicatorcolor=[
                ("selected", palette["accent"]),
                ("!selected", palette["input"]),
            ],
        )

        style.configure(
            "Treeview",
            background=palette["tree"],
            fieldbackground=palette["tree"],
            foreground=palette["text"],
            bordercolor=palette["border"],
            rowheight=25,
            relief="flat"
        )

        style.configure(
            "Treeview.Heading",
            background=palette["panel_alt"],
            foreground=palette["text"],
            bordercolor=palette["border"],
            padding=6,
            relief="flat",
            font=("Segoe UI", 9, "bold")
        )

        style.map(
            "Treeview",
            background=[
                ("selected", palette["selection"]),
            ],
            foreground=[
                ("selected", palette["selection_text"]),
            ],
        )

        style.map(
            "Treeview.Heading",
            background=[
                ("active", palette["button_hover"]),
            ]
        )

        style.configure(
            "Vertical.TScrollbar",
            background=palette["button"],
            troughcolor=palette["panel"],
            bordercolor=palette["panel"],
            arrowcolor=palette["text"]
        )

        style.configure(
            "Horizontal.TScrollbar",
            background=palette["button"],
            troughcolor=palette["panel"],
            bordercolor=palette["panel"],
            arrowcolor=palette["text"]
        )

        self.root.option_add(
            "*TCombobox*Listbox.background",
            palette["input"]
        )

        self.root.option_add(
            "*TCombobox*Listbox.foreground",
            palette["input_text"]
        )

        self.root.option_add(
            "*TCombobox*Listbox.selectBackground",
            palette["selection"]
        )

        self.root.option_add(
            "*TCombobox*Listbox.selectForeground",
            palette["selection_text"]
        )

    def change_theme(self, event=None):
        selected = self.theme.get()

        if selected not in THEMES:
            self.theme.set("dark")

        self.apply_theme()
        self.build_ui()
        self.refresh_table()
        self.save_settings()

    def change_language(self, event=None):
        self.build_ui()
        self.refresh_table()
        self.save_settings()

    # ---------------------------------------------------------
    # СВОРАЧИВАНИЕ ПАНЕЛИ ПУТЕЙ
    # ---------------------------------------------------------

    def toggle_paths_panel(self):
        self.paths_expanded = not self.paths_expanded

        if self.paths_expanded:
            self.paths_frame.grid()
        else:
            self.paths_frame.grid_remove()

        self.update_paths_toggle_button()
        self.save_settings()

        self.root.update_idletasks()

    def update_paths_toggle_button(self):
        if not hasattr(self, "paths_toggle_button"):
            return

        if self.paths_expanded:
            label = self.t("paths_hide")
        else:
            label = self.t("paths_show")

        self.paths_toggle_button.configure(
            text=label
        )

    # ---------------------------------------------------------
    # КЭШ ПРОСЛУШИВАНИЯ
    # ---------------------------------------------------------

    def cleanup_old_preview_cache(self):
        """
        Удаляет содержимое папки предпрослушивания,
        оставшееся от предыдущих запусков.
        """

        try:
            if not self.preview_directory.exists():
                return

            for item in self.preview_directory.iterdir():
                try:
                    if item.is_symlink() or item.is_file():
                        item.unlink()

                    elif item.is_dir():
                        shutil.rmtree(item)

                except OSError:
                    continue

        except OSError:
            pass

    def register_preview_file(self, file_path):
        path = Path(file_path)

        with self.preview_files_lock:
            self.session_preview_files.add(path)

    def cleanup_session_preview_files(self):
        with self.preview_files_lock:
            files_to_delete = list(
                self.session_preview_files
            )

        successfully_deleted = set()

        for file_path in files_to_delete:
            try:
                file_path.unlink(missing_ok=True)
                successfully_deleted.add(file_path)

            except OSError:
                continue

        with self.preview_files_lock:
            self.session_preview_files.difference_update(
                successfully_deleted
            )

    # ---------------------------------------------------------
    # ПОИСК ПЛЕЕРА
    # ---------------------------------------------------------

    def find_default_player(self):
        candidates = [
            "mpc-hc.exe",
            "mpc-hc64.exe",
            "mpc-hc",
            "mpv.exe",
            "mpv",
        ]

        for candidate in candidates:
            result = find_program(candidate)

            if result:
                return result

        possible_paths = [
            Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            / "MPC-HC"
            / "mpc-hc64.exe",

            Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            / "MPC-HC"
            / "mpc-hc.exe",

            Path(os.environ.get("ProgramFiles", "C:/Program Files"))
            / "K-Lite Codec Pack"
            / "MPC-HC"
            / "mpc-hc64.exe",

            Path(os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)"))
            / "MPC-HC"
            / "mpc-hc.exe",
        ]

        for path in possible_paths:
            if path.is_file():
                return str(path)

        return ""

    def t(self, key):
        return self.texts[self.language.get()].get(key, key)

    def log(self, message):
        if not hasattr(self, "log_box"):
            return

        try:
            self.log_box.configure(state="normal")

            self.log_box.insert(
                "end",
                message + "\n"
            )

            self.log_box.see("end")
            self.log_box.configure(state="disabled")

        except tk.TclError:
            pass

    # ---------------------------------------------------------
    # ИНТЕРФЕЙС
    # ---------------------------------------------------------

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        palette = self.palette

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=0)
        self.root.rowconfigure(2, weight=1)

        # -----------------------------------------------------
        # ВЕРХНЯЯ ПАНЕЛЬ
        # -----------------------------------------------------

        header = ttk.Frame(
            self.root,
            padding=10
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        ttk.Label(
            header,
            text=f"{MEx_MTFC_ET_NAME} {MEx_MTFC_ET_VERSION}",
            font=("Segoe UI", 17, "bold")
        ).pack(side="left")

        ttk.Label(
            header,
            text=MEx_MTFC_ET_AUTHOR,
            foreground=palette["muted"]
        ).pack(side="left", padx=12)

        settings_frame = ttk.Frame(header)
        settings_frame.pack(side="right")

        # Кнопка сворачивания панели путей.

        self.paths_toggle_button = ttk.Button(
            settings_frame,
            command=self.toggle_paths_panel
        )

        self.paths_toggle_button.pack(
            side="left",
            padx=(0, 12)
        )

        self.update_paths_toggle_button()

        ttk.Label(
            settings_frame,
            text=self.t("language")
        ).pack(side="left", padx=(5, 3))

        language_box = ttk.Combobox(
            settings_frame,
            textvariable=self.language,
            values=["ru", "en"],
            state="readonly",
            width=5
        )

        language_box.pack(side="left", padx=(0, 12))

        language_box.bind(
            "<<ComboboxSelected>>",
            self.change_language
        )

        ttk.Label(
            settings_frame,
            text=self.t("theme")
        ).pack(side="left", padx=(5, 3))

        theme_box = ttk.Combobox(
            settings_frame,
            values=[
                self.t("theme_dark"),
                self.t("theme_light"),
            ],
            state="readonly",
            width=10
        )

        self.theme_box = theme_box

        self.update_theme_display()

        theme_box.pack(side="left")

        theme_box.bind(
            "<<ComboboxSelected>>",
            self.on_theme_selected
        )

        # -----------------------------------------------------
        # ПАНЕЛЬ ПУТЕЙ
        # -----------------------------------------------------

        paths_frame = ttk.LabelFrame(
            self.root,
            text=self.t("paths"),
            padding=10
        )

        self.paths_frame = paths_frame

        paths_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=5
        )

        paths_frame.columnconfigure(1, weight=1)

        self.path_widgets = []

        self.add_path_row(
            paths_frame, 0, "game",
            self.game_path, "directory"
        )

        self.add_path_row(
            paths_frame, 1, "tools",
            self.tools_path, "directory"
        )

        self.add_path_row(
            paths_frame, 2, "ffmpeg",
            self.ffmpeg_path, "file"
        )

        self.add_path_row(
            paths_frame, 3, "ffprobe",
            self.ffprobe_path, "file"
        )

        self.add_path_row(
            paths_frame, 4, "output",
            self.output_path, "directory"
        )

        self.add_path_row(
            paths_frame, 5, "player",
            self.player_path, "file"
        )

        buttons_frame = ttk.Frame(paths_frame)

        buttons_frame.grid(
            row=6,
            column=0,
            columnspan=3,
            sticky="ew",
            pady=(10, 0)
        )

        self.check_button = ttk.Button(
            buttons_frame,
            text=self.t("check"),
            command=self.check_paths
        )

        self.check_button.pack(
            side="left",
            padx=3
        )

        self.scan_button = ttk.Button(
            buttons_frame,
            text=self.t("scan"),
            command=self.start_scan
        )

        self.scan_button.pack(
            side="left",
            padx=3
        )

        # Восстанавливаем сохранённое состояние панели.

        if not self.paths_expanded:
            paths_frame.grid_remove()

        # -----------------------------------------------------
        # ОСНОВНАЯ РАБОЧАЯ ОБЛАСТЬ
        # -----------------------------------------------------

        main_frame = ttk.Frame(
            self.root,
            padding=(10, 5)
        )

        main_frame.grid(
            row=2,
            column=0,
            sticky="nsew"
        )

        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # -----------------------------------------------------
        # ПОИСК
        # -----------------------------------------------------

        search_frame = ttk.Frame(main_frame)

        search_frame.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 5)
        )

        ttk.Label(
            search_frame,
            text=self.t("search")
        ).pack(side="left")
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var
        )

        self.search_entry = search_entry

        search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=8
        )

        search_entry.bind("<Return>", self.apply_search)
        search_entry.bind("<Control-KeyPress>", self.paste_search_text_shortcut)
        search_entry.bind("<Shift-Insert>", self.paste_search_text)
        search_entry.bind("<Control-c>", self.copy_search_text)
        search_entry.bind("<Control-C>", self.copy_search_text)
        search_entry.bind("<Control-x>", self.cut_search_text)
        search_entry.bind("<Control-X>", self.cut_search_text)
        search_entry.bind("<Control-a>", self.select_all_search_text)
        search_entry.bind("<Control-A>", self.select_all_search_text)
        search_entry.bind("<Button-3>", self.show_search_context_menu)
        search_entry.bind("<Button-2>", self.show_search_context_menu)

        self.search_button = ttk.Button(
            search_frame,
            text=self.t("search_button"),
            command=self.apply_search
        )

        self.search_button.pack(
            side="left",
            padx=3
        )

        # -----------------------------------------------------
        # ФИЛЬТРЫ
        # -----------------------------------------------------

        filter_frame = ttk.LabelFrame(
            main_frame,
            text=self.t("filters"),
            padding=7
        )

        filter_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 5)
        )

        self.all_checkbox = ttk.Checkbutton(
            filter_frame,
            text=self.t("all"),
            variable=self.show_all_var,
            command=self.refresh_table
        )

        self.all_checkbox.pack(
            side="left",
            padx=5
        )

        self.category_checkboxes = {}

        for category in CATEGORY_KEYS:
            checkbox = ttk.Checkbutton(
                filter_frame,
                text=self.t(category),
                variable=self.category_vars[category],
                command=self.category_filter_changed
            )

            checkbox.pack(
                side="left",
                padx=5
            )

            self.category_checkboxes[category] = checkbox

        # -----------------------------------------------------
        # ТАБЛИЦА РЕСУРСОВ
        # -----------------------------------------------------

        table_frame = ttk.Frame(main_frame)

        table_frame.grid(
            row=2,
            column=0,
            sticky="nsew"
        )

        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = (
            "name",
            "path",
            "category",
            "archive",
            "package",
            "size",
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="extended"
        )

        column_widths = {
            "name": 180,
            "path": 400,
            "category": 110,
            "archive": 150,
            "package": 150,
            "size": 100,
        }

        for column in columns:
            self.tree.heading(
                column,
                text=self.t(column)
            )

            self.tree.column(
                column,
                width=column_widths[column],
                minwidth=60,
                stretch=(column == "path")
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self.tree.bind(
            "<Double-1>",
            self.on_double_click
        )

        self.context_menu = tk.Menu(
            self.root,
            tearoff=0,
            background=palette["menu"],
            foreground=palette["text"],
            activebackground=palette["selection"],
            activeforeground=palette["selection_text"],
            borderwidth=1,
            relief="solid"
        )

        self.context_menu.add_command(
            label=self.t("context_play"),
            command=self.play_selected
        )

        self.context_menu.add_command(
            label=self.t("context_export"),
            command=self.export_selected
        )

        self.context_menu.add_separator()

        self.context_menu.add_command(
            label=self.t("context_copy"),
            command=self.copy_selected_path
        )

        self.tree.bind(
            "<Button-3>",
            self.show_context_menu
        )

        # -----------------------------------------------------
        # СОРТИРОВКА
        # -----------------------------------------------------

        sorting_frame = ttk.Frame(main_frame)

        sorting_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=5
        )

        ttk.Label(
            sorting_frame,
            text=self.t("sort")
        ).pack(side="left", padx=3)

        self.sort_box = ttk.Combobox(
            sorting_frame,
            textvariable=self.sort_display_var,
            values=[
                self.t("sort_default"),
                self.t("sort_asc"),
                self.t("sort_desc"),
            ],
            state="readonly",
            width=28
        )

        self.sort_box.pack(side="left", padx=5)

        self.sort_box.bind(
            "<<ComboboxSelected>>",
            self.change_sort
        )

        self.update_sort_display()

        # -----------------------------------------------------
        # КНОПКИ ОПЕРАЦИЙ
        # -----------------------------------------------------

        operations_frame = ttk.Frame(main_frame)

        operations_frame.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=5
        )

        self.play_button = ttk.Button(
            operations_frame,
            text=self.t("play"),
            command=self.play_selected
        )

        self.play_button.pack(
            side="left",
            padx=3
        )

        self.export_button = ttk.Button(
            operations_frame,
            text=self.t("export_selected"),
            command=self.export_selected
        )

        self.export_button.pack(
            side="left",
            padx=3
        )

        self.select_visible_button = ttk.Button(
            operations_frame,
            text=self.t("select_visible"),
            command=self.select_all_visible
        )

        self.select_visible_button.pack(
            side="left",
            padx=3
        )

        self.clear_selection_button = ttk.Button(
            operations_frame,
            text=self.t("clear_selection"),
            command=self.clear_selection
        )

        self.clear_selection_button.pack(
            side="left",
            padx=3
        )

        self.counter_label = ttk.Label(
            operations_frame,
            text=self.t("resources_found") + " 0"
        )

        self.counter_label.pack(
            side="right",
            padx=5
        )

        # -----------------------------------------------------
        # ЖУРНАЛ
        # -----------------------------------------------------

        log_frame = ttk.LabelFrame(
            main_frame,
            text=self.t("log"),
            padding=5
        )

        log_frame.grid(
            row=5,
            column=0,
            sticky="ew",
            pady=(5, 0)
        )

        self.log_box = tk.Text(
            log_frame,
            height=7,
            wrap="word",
            state="disabled",
            background=palette["log"],
            foreground=palette["text"],
            insertbackground=palette["text"],
            selectbackground=palette["selection"],
            selectforeground=palette["selection_text"],
            relief="flat",
            borderwidth=0,
            padx=7,
            pady=7,
            font=("Consolas", 9)
        )

        self.log_box.pack(
            fill="both",
            expand=True
        )

        self.log(self.t("ready"))
        self.refresh_table()


    def paste_search_text(self, event=None):
        """Вставляет текст из буфера обмена в поле поиска."""
        try:
            clipboard_text = self.root.clipboard_get()
        except tk.TclError:
            return "break"

        try:
            entry = self.search_entry

            try:
                selection_start = entry.index("sel.first")
                selection_end = entry.index("sel.last")
                entry.delete(selection_start, selection_end)
                insert_position = selection_start
            except tk.TclError:
                insert_position = entry.index(tk.INSERT)

            entry.insert(insert_position, clipboard_text)
            entry.icursor(insert_position + len(clipboard_text))

        except tk.TclError:
            pass

        return "break"

    def paste_search_text_shortcut(self, event):
        """Вставка по Ctrl+V независимо от раскладки."""
        if event.keycode == 86:
            return self.paste_search_text(event)

        return None

    def copy_search_text(self, event=None):
        """Копирует выделенный текст из поля поиска."""
        try:
            selected_text = self.search_entry.selection_get()
            self.root.clipboard_clear()
            self.root.clipboard_append(selected_text)
        except tk.TclError:
            pass

        return "break"

    def cut_search_text(self, event=None):
        """Вырезает выделенный текст из поля поиска."""
        try:
            entry = self.search_entry
            selected_text = entry.selection_get()
            self.root.clipboard_clear()
            self.root.clipboard_append(selected_text)
            entry.delete("sel.first", "sel.last")
        except tk.TclError:
            pass

        return "break"

    def select_all_search_text(self, event=None):
        """Выделяет весь текст в поле поиска."""
        try:
            self.search_entry.selection_range(0, tk.END)
            self.search_entry.icursor(tk.END)
        except tk.TclError:
            pass

        return "break"

    def show_search_context_menu(self, event):
        """Показывает контекстное меню поля поиска."""
        entry = self.search_entry
        entry.focus_set()

        menu = tk.Menu(
            self.root,
            tearoff=0
        )

        menu.add_command(
            label="Вставить (текст из буфера)",
            command=self.paste_search_text
        )

        menu.add_command(
            label="Копировать",
            command=self.copy_search_text
        )

        menu.add_command(
            label="Вырезать",
            command=self.cut_search_text
        )

        menu.add_separator()

        menu.add_command(
            label="Выделить всё",
            command=self.select_all_search_text
        )

        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

        return "break"

    def update_theme_display(self):
        if not hasattr(self, "theme_box"):
            return

        key = (
            "theme_dark"
            if self.theme.get() == "dark"
            else "theme_light"
        )

        self.theme_box.set(self.t(key))

    def on_theme_selected(self, event=None):
        selected = self.theme_box.get()

        if selected == self.t("theme_light"):
            self.theme.set("light")
        else:
            self.theme.set("dark")

        self.change_theme()

    def update_sort_display(self):
        if not hasattr(self, "sort_display_var"):
            return

        mapping = {
            "default": "sort_default",
            "asc": "sort_asc",
            "desc": "sort_desc",
        }

        self.sort_display_var.set(
            self.t(mapping[self.sort_mode])
        )

    def add_path_row(self, parent, row, key, variable, kind):
        ttk.Label(
            parent,
            text=self.t(key)
        ).grid(
            row=row,
            column=0,
            sticky="w",
            pady=3,
            padx=(0, 10)
        )

        entry = ttk.Entry(
            parent,
            textvariable=variable,
            state=("readonly" if key == "output" else "normal")
        )

        entry.grid(
            row=row,
            column=1,
            sticky="ew",
            pady=3
        )

        button = ttk.Button(
            parent,
            text=self.t("browse"),
            command=lambda: self.browse_path(variable, kind),
            state=("disabled" if key == "output" else "normal")
        )

        button.grid(
            row=row,
            column=2,
            padx=(5, 0),
            pady=3
        )

        self.path_widgets.append((key, button))

    def browse_path(self, variable, kind):
        if kind == "directory":
            result = filedialog.askdirectory()
        else:
            result = filedialog.askopenfilename(
                filetypes=[
                    ("Executable files", "*.exe"),
                    ("All files", "*.*"),
                ]
            )

        if result:
            variable.set(result)

            # Если изменили путь экспорта,
            # сохраняем новое значение и создаём папку.

            if variable is self.output_path:
                try:
                    Path(result).mkdir(
                        parents=True,
                        exist_ok=True
                    )
                except OSError as error:
                    messagebox.showerror(
                        MEx_MTFC_ET_NAME,
                        str(error)
                    )

                self.save_settings()

    # ---------------------------------------------------------
    # ПОИСК И СОРТИРОВКА
    # ---------------------------------------------------------

    def apply_search(self, event=None):
        self.applied_search = (
            self.search_var.get().strip().lower()
        )

        self.refresh_table()

        self.log(
            f"{self.t('search_applied')} "
            f"{self.search_var.get().strip()}"
        )

        return "break"

    def category_filter_changed(self):
        self.show_all_var.set(False)
        self.refresh_table()

    def change_sort(self, event=None):
        selected = self.sort_display_var.get()

        if selected == self.t("sort_asc"):
            self.sort_mode = "asc"

        elif selected == self.t("sort_desc"):
            self.sort_mode = "desc"

        else:
            self.sort_mode = "default"

        self.refresh_table()

    # ---------------------------------------------------------
    # ПРОВЕРКА ПУТЕЙ
    # ---------------------------------------------------------

    def check_paths(self):
        game = Path(self.game_path.get())
        tools = Path(self.tools_path.get())

        if not game.is_dir():
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("select_game")
            )
            return

        if not tools.is_dir():
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("select_tools")
            )
            return

        parser = tools / "metro_vfx.py"

        if not parser.is_file():
            messagebox.showerror(
                MEx_MTFC_ET_NAME,
                self.t("missing_parser")
            )
            return

        self.log(self.t("paths_ok"))

        messagebox.showinfo(
            MEx_MTFC_ET_NAME,
            self.t("paths_ok")
        )

    # ---------------------------------------------------------
    # КАТАЛОГ TXT
    # ---------------------------------------------------------

    def get_catalog_path(self):
        return (
            Path(self.output_path.get())
            / "MEx_MTFC_ET_Resource_Catalog.txt"
        )

    def load_resource_catalog(self):
        catalog_path = self.get_catalog_path()
        self.catalog_file = catalog_path

        if not catalog_path.is_file():
            self.log(self.t("catalog_not_found"))
            return

        try:
            content = catalog_path.read_text(
                encoding="utf-8"
            )

            first_line, separator, json_content = (
                content.partition("\n")
            )

            if (
                not separator
                or first_line.strip() != MEx_MTFC_ET_CATALOG_SIGNATURE
            ):
                raise ValueError(self.t("catalog_invalid"))

            catalog_data = json.loads(json_content)

            if not isinstance(catalog_data, dict):
                raise ValueError(self.t("catalog_invalid"))

            if catalog_data.get("version") != 1:
                raise ValueError(self.t("catalog_invalid"))

            records = catalog_data.get("resources")

            if not isinstance(records, list):
                raise ValueError(self.t("catalog_invalid"))

            required_fields = {
                "name",
                "path",
                "category",
                "archive",
                "archive_full",
                "package",
                "size",
                "entry_index",
            }

            validated_records = []

            for record in records:
                if not isinstance(record, dict):
                    continue

                if not required_fields.issubset(record.keys()):
                    continue

                if record["category"] not in CATEGORY_KEYS:
                    record["category"] = "other"

                try:
                    record["entry_index"] = int(
                        record["entry_index"]
                    )
                except (TypeError, ValueError):
                    continue

                if record["entry_index"] < 0:
                    continue

                try:
                    if record["size"] is not None:
                        record["size"] = max(
                            0,
                            int(record["size"])
                        )
                except (TypeError, ValueError):
                    record["size"] = None

                validated_records.append(record)

            self.resources = validated_records
            self.refresh_table()

            self.log(
                f"{self.t('catalog_loaded')} {catalog_path}"
            )

            self.log(
                f"{self.t('resources_found')} "
                f"{len(self.resources)}"
            )

        except Exception as error:
            self.resources = []
            self.refresh_table()

            self.log(
                f"{self.t('catalog_invalid')} {error}"
            )

    def save_resource_catalog(self, resources=None):
        if resources is None:
            resources = self.resources

        output = Path(self.output_path.get())

        try:
            output.mkdir(
                parents=True,
                exist_ok=True
            )

            catalog_path = (
                output / "MEx_MTFC_ET_Resource_Catalog.txt"
            )

            catalog_data = {
                "version": 1,
                "application": MEx_MTFC_ET_NAME,
                "application_version": MEx_MTFC_ET_VERSION,
                "resource_count": len(resources),
                "resources": resources,
            }

            temporary_path = catalog_path.with_suffix(
                ".txt.tmp"
            )

            with temporary_path.open(
                "w",
                encoding="utf-8"
            ) as file:

                file.write(MEx_MTFC_ET_CATALOG_SIGNATURE + "\n")

                json.dump(
                    catalog_data,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(
                temporary_path,
                catalog_path
            )

            self.catalog_file = catalog_path

            self.log(
                f"{self.t('catalog_saved')} {catalog_path}"
            )

            return True

        except Exception as error:
            self.log(
                f"{self.t('catalog_error')} {error}"
            )

            return False

    def start_scan(self):
        if (
            self.scan_running
            or self.export_running
            or self.preview_running
        ):
            messagebox.showinfo(
                MEx_MTFC_ET_NAME,
                self.t("busy")
            )
            return

        game = Path(self.game_path.get())
        tools = Path(self.tools_path.get())

        if not game.is_dir() or not tools.is_dir():
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("no_selection")
            )
            return

        parser = tools / "metro_vfx.py"

        if not parser.is_file():
            messagebox.showerror(
                MEx_MTFC_ET_NAME,
                self.t("missing_parser")
            )
            return

        confirmed = messagebox.askyesno(
            self.t("scan_warning_title"),
            self.t("scan_warning")
        )

        if not confirmed:
            return

        try:
            Path(self.output_path.get()).mkdir(
                parents=True,
                exist_ok=True
            )

        except Exception as error:
            messagebox.showerror(
                MEx_MTFC_ET_NAME,
                str(error)
            )
            return

        self.scan_running = True
        self.scan_candidate_resources = []
        self.scan_archive_errors = 0

        self.scan_button.configure(
            state="disabled"
        )

        self.log(self.t("scan_started"))

        self.scan_thread = threading.Thread(
            target=self.scan_worker,
            args=(
                str(game),
                str(parser),
            ),
            daemon=True
        )

        self.scan_thread.start()

    def scan_worker(self, game_path, parser_path):
        try:
            module = self.load_archive_module(parser_path)

            archive_paths = sorted(
                path
                for path in Path(game_path).rglob("*")
                if path.is_file()
                and path.suffix.lower() == ".vfx"
            )

            if not archive_paths:
                self.scan_queue.put({
                    "type": "no_archives"
                })

                self.scan_queue.put({
                    "type": "finished",
                    "total": 0,
                    "archives": 0,
                })

                return

            total_archives = len(archive_paths)
            total_resources = 0

            for archive_number, archive_path in enumerate(
                archive_paths,
                start=1
            ):
                try:
                    vfx = module.Vfx.parse(str(archive_path))

                    entries = list(
                        get_attribute(vfx, "entries", [])
                    )

                    packages = get_attribute(
                        vfx,
                        "packages",
                        []
                    )

                    archive_records = []

                    for entry_index, entry in enumerate(entries):
                        is_file = get_attribute(
                            entry,
                            "is_file",
                            True
                        )

                        if not is_file:
                            continue

                        internal_path = get_attribute(
                            entry,
                            "path",
                            None
                        )

                        if internal_path is None:
                            continue

                        internal_path = str(
                            internal_path
                        ).replace("\\", "/")

                        if not internal_path:
                            continue

                        name = Path(internal_path).name

                        pak_idx = get_attribute(
                            entry,
                            "pak_idx",
                            None
                        )

                        package_name = "?"

                        if pak_idx is not None:
                            try:
                                package = packages[int(pak_idx)]

                                package_name = str(
                                    get_attribute(
                                        package,
                                        "name",
                                        "?"
                                    )
                                )

                            except Exception:
                                package_name = "?"

                        size = get_attribute(
                            entry,
                            "size_u",
                            None
                        )

                        if size is None:
                            size = get_attribute(
                                entry,
                                "size",
                                None
                            )

                        try:
                            size = int(size) if size is not None else None
                            if size is not None and size < 0:
                                size = None
                        except (TypeError, ValueError):
                            size = None

                        category = classify_resource(
                            internal_path
                        )

                        record = {
                            "name": name,
                            "path": internal_path,
                            "category": category,
                            "archive": archive_path.name,
                            "archive_full": str(archive_path),
                            "package": package_name,
                            "size": size,
                            "entry_index": entry_index,
                        }

                        archive_records.append(record)

                    total_resources += len(archive_records)

                    self.scan_queue.put({
                        "type": "archive",
                        "records": archive_records,
                        "archive": archive_path.name,
                        "number": archive_number,
                        "total": total_archives,
                        "count": len(archive_records),
                    })

                except Exception as error:
                    self.scan_queue.put({
                        "type": "archive_error",
                        "archive": str(archive_path),
                        "error": str(error),
                    })

            self.scan_queue.put({
                "type": "finished",
                "total": total_resources,
                "archives": total_archives,
            })

        except Exception as error:
            self.scan_queue.put({
                "type": "fatal_error",
                "error": str(error),
            })

    def load_archive_module(self, parser_path):
        spec = importlib.util.spec_from_file_location(
            "MEx_MTFC_ET_archive_parser",
            parser_path
        )

        if spec is None or spec.loader is None:
            raise RuntimeError("Cannot load metro_vfx.py")

        module = importlib.util.module_from_spec(spec)

        sys.modules[spec.name] = module
        spec.loader.exec_module(module)

        return module

    # ---------------------------------------------------------
    # ВЫБОР РЕСУРСОВ
    # ---------------------------------------------------------

    def get_selected_resources(self):
        selected_items = self.tree.selection()
        resources = []

        for item_id in selected_items:
            resource_index = self.tree_resource_map.get(item_id)

            if resource_index is None:
                continue

            if 0 <= resource_index < len(self.resources):
                resources.append(
                    self.resources[resource_index]
                )

        return resources

    def select_all_visible(self):
        items = self.tree.get_children()
        self.tree.selection_set(items)

        self.log(
            f"{self.t('visible')} {len(items)}"
        )

    def clear_selection(self):
        self.tree.selection_remove(
            self.tree.selection()
        )

    def copy_selected_path(self):
        selected = self.get_selected_resources()

        if not selected:
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(selected[0]["path"])

        self.log(
            f"Copied: {selected[0]['path']}"
        )

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)

        if item:
            if item not in self.tree.selection():
                self.tree.selection_set(item)

            self.context_menu.tk_popup(
                event.x_root,
                event.y_root
            )

    def on_double_click(self, event):
        item = self.tree.identify_row(event.y)

        if not item:
            return

        if item not in self.tree.selection():
            self.tree.selection_set(item)

        selected = self.get_selected_resources()

        if not selected:
            return

        resource = selected[0]

        if resource["category"] == "audio":
            self.play_selected()

    # ---------------------------------------------------------
    # ИЗВЛЕЧЕНИЕ И ЭКСПОРТ
    # ---------------------------------------------------------

    def export_selected(self):
        if self.export_running:
            messagebox.showinfo(
                MEx_MTFC_ET_NAME,
                self.t("export_busy")
            )
            return

        if self.scan_running or self.preview_running:
            messagebox.showinfo(
                MEx_MTFC_ET_NAME,
                self.t("busy")
            )
            return

        selected = self.get_selected_resources()

        if not selected:
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("nothing_selected")
            )
            return

        output = Path(self.output_path.get())

        try:
            output.mkdir(
                parents=True,
                exist_ok=True
            )

        except Exception as error:
            messagebox.showerror(
                MEx_MTFC_ET_NAME,
                str(error)
            )
            return

        self.export_running = True

        self.export_button.configure(
            state="disabled"
        )

        self.log(self.t("export_started"))

        self.export_thread = threading.Thread(
            target=self.export_worker,
            args=(
                selected,
                str(output),
                str(Path(self.tools_path.get()) / "metro_vfx.py"),
                str(self.game_path.get()),
            ),
            daemon=True
        )

        self.export_thread.start()

    def export_worker(
        self,
        selected,
        output_path,
        parser_path,
        game_path
    ):
        try:
            module = self.load_archive_module(parser_path)

            # Теперь output_path уже указывает на Exported_Resources.
            # Не создаём внутри неё ещё одну такую же папку.

            output_root = Path(output_path)

            output_root.mkdir(
                parents=True,
                exist_ok=True
            )

            archive_cache = {}

            exported = 0
            errors = []
            manifest_records = []
            catalog_records_to_add = []

            # Манифест для Inception должен содержать ВСЕ ресурсы,
            # экспортированные в эту папку за несколько запусков.
            # Сначала читаем предыдущий манифест, затем объединяем его
            # с текущей партией, а не перезаписываем только текущей партией.
            manifest_path = output_root / "Exported_Resources_Metadata.txt"
            existing_manifest_records = []

            if manifest_path.exists():
                try:
                    with manifest_path.open("r", encoding="utf-8-sig") as file:
                        signature = file.readline().strip()
                        if signature != "MEX_MTFC_ET_EXPORT_V1":
                            raise RuntimeError(
                                "Неверная сигнатура существующего "
                                "Exported_Resources_Metadata.txt. "
                                "Файл не будет перезаписан."
                            )

                        existing_manifest = json.load(file)

                    if existing_manifest.get("format") != "MEX_MTFC_ET_EXPORT_V1":
                        raise RuntimeError(
                            "Неверный формат существующего "
                            "Exported_Resources_Metadata.txt. "
                            "Файл не будет перезаписан."
                        )

                    records_value = existing_manifest.get("resources", [])
                    if not isinstance(records_value, list):
                        raise RuntimeError(
                            "Некорректный список resources в существующем "
                            "Exported_Resources_Metadata.txt. "
                            "Файл не будет перезаписан."
                        )

                    existing_manifest_records = [
                        record for record in records_value
                        if isinstance(record, dict)
                    ]

                except Exception as error:
                    self.scan_queue.put({
                        "type": "export_error",
                        "message": (
                            "Не удалось объединить существующий манифест: "
                            f"{error}"
                        ),
                    })
                    raise

            # Быстрый индекс уже экспортированных ресурсов: повторный экспорт
            # не должен создавать копии с суффиксами вроде _entry123.
            def manifest_record_key(record):
                return (
                    str(record.get("archive_full", "")).replace("\\", "/").casefold(),
                    str(record.get("internal_path", "")).replace("\\", "/").casefold(),
                    str(record.get("entry_index", "")),
                )

            existing_manifest_by_key = {
                manifest_record_key(record): record
                for record in existing_manifest_records
                if manifest_record_key(record) != ("", "", "")
            }
            skipped_existing = 0

            for number, resource in enumerate(
                selected,
                start=1
            ):
                try:
                    archive_full = resource["archive_full"]

                    if archive_full not in archive_cache:
                        archive_cache[archive_full] = (
                            module.Vfx.parse(archive_full)
                        )

                    vfx = archive_cache[archive_full]

                    entries = list(
                        get_attribute(vfx, "entries", [])
                    )

                    entry_index = int(
                        resource["entry_index"]
                    )

                    if entry_index < 0 or entry_index >= len(entries):
                        raise RuntimeError(
                            "Entry index is out of range."
                        )

                    entry = entries[entry_index]

                    actual_path = str(
                        get_attribute(entry, "path", "")
                    ).replace("\\", "/")

                    if actual_path != resource["path"]:
                        raise RuntimeError(
                            "Internal path verification failed."
                        )

                    resource_key = (
                        str(archive_full).replace("\\", "/").casefold(),
                        str(resource["path"]).replace("\\", "/").casefold(),
                        str(entry_index),
                    )
                    previous_record = existing_manifest_by_key.get(resource_key)
                    if previous_record:
                        previous_exported_path = str(
                            previous_record.get("exported_path", "")
                        )
                        previous_file = output_root / safe_internal_path(
                            previous_exported_path
                        ) if previous_exported_path else None
                        if previous_file is not None and previous_file.is_file():
                            # Если предыдущая версия программы уже создала
                            # файл с суффиксом _entry..., переносим его на
                            # штатный путь без суффикса, когда это безопасно.
                            expected_path = output_root / safe_internal_path(
                                resource["path"]
                            )
                            if previous_file != expected_path and not expected_path.exists():
                                expected_path.parent.mkdir(parents=True, exist_ok=True)
                                previous_file.replace(expected_path)
                                previous_record["exported_path"] = expected_path.relative_to(
                                    output_root
                                ).as_posix()
                            skipped_existing += 1
                            catalog_records_to_add.append(dict(resource))
                            self.scan_queue.put({
                                "type": "export_progress",
                                "number": number,
                                "total": len(selected),
                                "path": resource["path"],
                            })
                            continue

                    data = vfx.read_file(entry)

                    if not isinstance(data, bytes):
                        data = bytes(data)

                    archive_path = Path(archive_full)
                    relative_path = safe_internal_path(
                        resource["path"]
                    )

                    # Внутренний путь VFX уже содержит нужную структуру
                    # (например, content/sounds/...). Не добавляем к нему
                    # путь архива или дополнительную папку content.
                    destination = output_root / relative_path

                    destination.parent.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    if destination.exists():
                        # Если файл уже лежит по целевому пути, не создаём
                        # рядом копию с _entry... и не перезаписываем его.
                        # Совпадение содержимого считаем уже выполненным экспортом.
                        try:
                            same_content = destination.is_file() and destination.read_bytes() == data
                        except OSError:
                            same_content = False

                        if not same_content:
                            errors.append(
                                f"{resource['path']}: файл с таким именем уже существует "
                                "и отличается по содержимому; экспорт пропущен, "
                                "чтобы не перезаписать существующий файл."
                            )
                            self.scan_queue.put({
                                "type": "export_progress",
                                "number": number,
                                "total": len(selected),
                                "path": resource["path"],
                            })
                            continue
                    else:
                        with destination.open("wb") as file:
                            file.write(data)
                        exported += 1

                    manifest_records.append({
                        "exported_path": destination.relative_to(
                            output_root
                        ).as_posix(),
                        "internal_path": str(resource["path"]).replace(
                            "\\", "/"
                        ),
                        "archive": resource["archive"],
                        "archive_full": archive_full,
                        "package": resource["package"],
                        "entry_index": entry_index,
                        "size": len(data),
                    })

                    # Добавляем в каталог только действительно экспортированный ресурс.
                    catalog_records_to_add.append(dict(resource))

                    self.scan_queue.put({
                        "type": "export_progress",
                        "number": number,
                        "total": len(selected),
                        "path": resource["path"],
                    })

                except Exception as error:
                    errors.append(
                        f"{resource['path']}: {error}"
                    )


            # Ключ идентифицирует исходную запись в игровом архиве.
            # Повторный экспорт того же ресурса обновит запись,
            # а новые ресурсы будут добавлены к ранее экспортированным.
            merged_by_key = {}
            for old_record in existing_manifest_records:
                key = manifest_record_key(old_record)
                if key != ("", "", ""):
                    merged_by_key[key] = old_record

            for new_record in manifest_records:
                key = manifest_record_key(new_record)
                if key != ("", "", ""):
                    merged_by_key[key] = new_record

            merged_manifest_records = list(merged_by_key.values())

            manifest_data = {
                "format": "MEX_MTFC_ET_EXPORT_V1",
                "resource_count": len(merged_manifest_records),
                "resources": merged_manifest_records,
            }
            temporary_manifest = manifest_path.with_suffix(".txt.tmp")

            with temporary_manifest.open("w", encoding="utf-8") as file:
                file.write("MEX_MTFC_ET_EXPORT_V1\n")
                json.dump(
                    manifest_data,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temporary_manifest, manifest_path)

            # ---------------------------------------------------------
            # ДОПОЛНЕНИЕ КАТАЛОГА ЭКСПОРТИРОВАННЫМИ РЕСУРСАМИ
            # ---------------------------------------------------------

            catalog_path = (
                output_root / "MEx_MTFC_ET_Resource_Catalog.txt"
            )

            catalog_resources = []

            if catalog_path.exists():
                with catalog_path.open("r", encoding="utf-8") as file:
                    signature = file.readline().rstrip("\r\n")

                    if signature != MEx_MTFC_ET_CATALOG_SIGNATURE:
                        raise RuntimeError(
                            "Invalid resource catalog signature. "
                            "The existing catalog was not modified."
                        )

                    existing_catalog = json.load(file)

                if not isinstance(existing_catalog, dict):
                    raise RuntimeError(
                        "Invalid resource catalog format."
                    )

                if existing_catalog.get("version") != 1:
                    raise RuntimeError(
                        "Unsupported resource catalog version."
                    )

                catalog_resources = existing_catalog.get(
                    "resources",
                    []
                )

                if not isinstance(catalog_resources, list):
                    raise RuntimeError(
                        "Invalid resources list in catalog."
                    )

            # Создаём набор ключей уже имеющихся записей.
            # Это предотвращает появление дубликатов.
            existing_keys = set()

            for item in catalog_resources:
                if not isinstance(item, dict):
                    continue

                key = (
                    str(item.get("archive_full", "")).lower(),
                    str(item.get("package", "")).lower(),
                    str(item.get("path", "")).replace("\\", "/").lower(),
                    int(item.get("entry_index", -1)),
                )

                existing_keys.add(key)

            # Добавляем только новые записи.
            for resource in catalog_records_to_add:
                key = (
                    str(resource.get("archive_full", "")).lower(),
                    str(resource.get("package", "")).lower(),
                    str(resource.get("path", "")).replace("\\", "/").lower(),
                    int(resource.get("entry_index", -1)),
                )

                if key in existing_keys:
                    continue

                catalog_resources.append(resource)
                existing_keys.add(key)

            catalog_data = {
                "version": 1,
                "application": MEx_MTFC_ET_NAME,
                "application_version": MEx_MTFC_ET_VERSION,
                "resource_count": len(catalog_resources),
                "resources": catalog_resources,
            }

            temporary_catalog = catalog_path.with_suffix(".txt.tmp")

            with temporary_catalog.open("w", encoding="utf-8") as file:
                file.write(
                    MEx_MTFC_ET_CATALOG_SIGNATURE + "\n"
                )

                json.dump(
                    catalog_data,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temporary_catalog, catalog_path)

            self.scan_queue.put({
                "type": "export_finished",
                "exported": exported,
                "errors": errors,
                "folder": str(output_root),
            })

        except Exception as error:
            self.scan_queue.put({
                "type": "export_fatal_error",
                "error": str(error),
            })

    # ---------------------------------------------------------
    # ПРОСЛУШИВАНИЕ АУДИО
    # ---------------------------------------------------------

    def play_selected(self):
        if self.preview_running:
            messagebox.showinfo(
                MEx_MTFC_ET_NAME,
                self.t("preview_busy")
            )
            return

        if self.scan_running or self.export_running:
            messagebox.showinfo(
                MEx_MTFC_ET_NAME,
                self.t("busy")
            )
            return

        selected = self.get_selected_resources()

        if not selected:
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("nothing_selected")
            )
            return

        resource = selected[0]

        if resource["category"] != "audio":
            messagebox.showwarning(
                MEx_MTFC_ET_NAME,
                self.t("not_audio")
            )
            return

        self.preview_running = True

        self.play_button.configure(
            state="disabled"
        )

        self.log(
            f"{self.t('preview_started')} "
            f"{resource['name']}"
        )

        self.preview_thread = threading.Thread(
            target=self.preview_worker,
            args=(
                resource,
                str(self.tools_path.get()),
                str(self.ffmpeg_path.get()),
                str(self.ffprobe_path.get()),
            ),
            daemon=True
        )

        self.preview_thread.start()

    def preview_worker(
        self,
        resource,
        tools_path,
        ffmpeg_path,
        ffprobe_path
    ):
        created_files = []

        try:
            parser_path = Path(tools_path) / "metro_vfx.py"

            module = self.load_archive_module(
                str(parser_path)
            )

            vfx = module.Vfx.parse(
                resource["archive_full"]
            )

            entries = list(
                get_attribute(vfx, "entries", [])
            )

            entry_index = int(
                resource["entry_index"]
            )

            if entry_index < 0 or entry_index >= len(entries):
                raise RuntimeError(
                    "Entry index is out of range."
                )

            entry = entries[entry_index]

            actual_path = str(
                get_attribute(entry, "path", "")
            ).replace("\\", "/")

            if actual_path != resource["path"]:
                raise RuntimeError(
                    "Resource path verification failed."
                )

            data = vfx.read_file(entry)

            if not isinstance(data, bytes):
                data = bytes(data)

            self.preview_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            safe_name = safe_internal_path(
                resource["name"]
            ).name

            temporary_source = (
                self.preview_directory
                / f"{resource['entry_index']}_{safe_name}"
            )

            self.register_preview_file(temporary_source)
            created_files.append(temporary_source)

            with temporary_source.open("wb") as file:
                file.write(data)

            if self.closing:
                self.cleanup_created_preview_files(created_files)
                return

            extension = temporary_source.suffix.lower()

            if extension in DIRECT_PLAY_EXTENSIONS:
                self.scan_queue.put({
                    "type": "preview_ready",
                    "path": str(temporary_source),
                    "resource": resource["name"],
                })
                return

            ffprobe = (
                Path(ffprobe_path)
                if ffprobe_path
                else None
            )

            ffmpeg = (
                Path(ffmpeg_path)
                if ffmpeg_path
                else None
            )

            if ffprobe and ffprobe.is_file():
                probe_result = subprocess.run(
                    [
                        str(ffprobe),
                        "-v", "error",
                        "-show_streams",
                        "-of", "json",
                        str(temporary_source),
                    ],
                    capture_output=True,
                    text=True,
                    timeout=60
                )

                if probe_result.returncode == 0:
                    try:
                        probe_data = json.loads(
                            probe_result.stdout
                        )

                        streams = probe_data.get(
                            "streams",
                            []
                        )

                        has_audio = any(
                            stream.get("codec_type") == "audio"
                            for stream in streams
                        )

                        if not has_audio:
                            raise RuntimeError(
                                self.t("probe_failed")
                            )

                    except json.JSONDecodeError:
                        raise RuntimeError(
                            self.t("probe_failed")
                        )

                elif not ffmpeg or not ffmpeg.is_file():
                    raise RuntimeError(
                        self.t("probe_failed")
                    )

            if not ffmpeg or not ffmpeg.is_file():
                raise RuntimeError(
                    self.t("ffmpeg_missing")
                )

            converted_file = (
                self.preview_directory
                / f"{resource['entry_index']}_{temporary_source.stem}.wav"
            )

            self.register_preview_file(converted_file)
            created_files.append(converted_file)

            conversion = subprocess.run(
                [
                    str(ffmpeg),
                    "-y",
                    "-i", str(temporary_source),
                    "-vn",
                    "-acodec", "pcm_s16le",
                    str(converted_file),
                ],
                capture_output=True,
                text=True,
                timeout=300
            )

            if (
                conversion.returncode != 0
                or not converted_file.is_file()
                or converted_file.stat().st_size == 0
            ):
                error_text = (
                    conversion.stderr[-1500:]
                    if conversion.stderr
                    else "FFmpeg conversion failed."
                )

                raise RuntimeError(error_text)

            if self.closing:
                self.cleanup_created_preview_files(created_files)
                return

            self.scan_queue.put({
                "type": "preview_ready",
                "path": str(converted_file),
                "resource": resource["name"],
            })

        except Exception as error:
            if self.closing:
                self.cleanup_created_preview_files(created_files)
                return

            self.scan_queue.put({
                "type": "preview_error",
                "error": str(error),
            })

    def cleanup_created_preview_files(self, files_to_delete):
        for file_path in files_to_delete:
            try:
                Path(file_path).unlink(missing_ok=True)

                with self.preview_files_lock:
                    self.session_preview_files.discard(
                        Path(file_path)
                    )

            except OSError:
                pass

    def open_external_player(self, audio_path):
        player = self.player_path.get().strip()

        try:
            if player:
                player_path = Path(player)

                if not player_path.is_file():
                    raise FileNotFoundError(
                        self.t("player_missing")
                    )

                subprocess.Popen([
                    str(player_path),
                    audio_path
                ])

            else:
                if sys.platform.startswith("win"):
                    os.startfile(audio_path)

                elif sys.platform == "darwin":
                    subprocess.Popen([
                        "open",
                        audio_path
                    ])

                else:
                    subprocess.Popen([
                        "xdg-open",
                        audio_path
                    ])

            self.log(
                f"{self.t('preview_ready')} {audio_path}"
            )

        except Exception as error:
            self.log(
                f"{self.t('player_open_error')} {error}"
            )

            messagebox.showerror(
                MEx_MTFC_ET_NAME,
                f"{self.t('player_open_error')}\n{error}"
            )

    # ---------------------------------------------------------
    # ОБНОВЛЕНИЕ ТАБЛИЦЫ
    # ---------------------------------------------------------

    def refresh_table(self):
        if not hasattr(self, "tree"):
            return

        self.tree.delete(
            *self.tree.get_children()
        )

        self.tree_resource_map = {}

        search_text = self.applied_search
        show_all = self.show_all_var.get()

        selected_categories = {
            category
            for category, variable
            in self.category_vars.items()
            if variable.get()
        }

        filtered_resources = []

        for resource_index, resource in enumerate(self.resources):
            if not show_all:
                if resource["category"] not in selected_categories:
                    continue

            if search_text:
                searchable = " ".join([
                    str(resource.get("name", "")),
                    str(resource.get("path", "")),
                    str(resource.get("archive", "")),
                    str(resource.get("package", "")),
                    str(resource.get("category", "")),
                ]).lower()

                if search_text not in searchable:
                    continue

            filtered_resources.append(
                (resource_index, resource)
            )

        def get_size_value(resource):
            try:
                value = resource.get("size")
                return int(value) if value is not None else 0
            except (TypeError, ValueError):
                return 0

        if self.sort_mode == "asc":
            filtered_resources.sort(
                key=lambda item: (
                    item[1].get("size") is None,
                    get_size_value(item[1]),
                    item[0],
                )
            )

        elif self.sort_mode == "desc":
            filtered_resources.sort(
                key=lambda item: (
                    item[1].get("size") is None,
                    -get_size_value(item[1]),
                    item[0],
                )
            )

        for resource_index, resource in filtered_resources:
            item_id = self.tree.insert(
                "",
                "end",
                values=(
                    resource["name"],
                    resource["path"],
                    self.t(resource["category"]),
                    resource["archive"],
                    resource["package"],
                    format_file_size(resource["size"]),
                )
            )

            self.tree_resource_map[item_id] = resource_index

        visible_count = len(filtered_resources)

        self.counter_label.configure(
            text=(
                f"{self.t('resources_found')} "
                f"{len(self.resources)}    |    "
                f"{self.t('visible')} "
                f"{visible_count}"
            )
        )

    # ---------------------------------------------------------
    # ОБРАБОТКА СОБЫТИЙ ПОТОКОВ
    # ---------------------------------------------------------

    def process_queue(self):
        if self.closing:
            return

        try:
            while True:
                event = self.scan_queue.get_nowait()
                event_type = event.get("type")

                if event_type == "archive":
                    records = event["records"]

                    self.scan_candidate_resources.extend(
                        records
                    )

                    self.log(
                        f"{self.t('scan_progress')} "
                        f"{event['archive']} "
                        f"({event['number']}/{event['total']})"
                    )

                elif event_type == "archive_error":
                    self.scan_archive_errors += 1

                    self.log(
                        f"{self.t('archive_error')} "
                        f"{event['archive']}: "
                        f"{event['error']}"
                    )

                elif event_type == "no_archives":
                    self.log(self.t("no_archives"))

                elif event_type == "finished":
                    self.scan_running = False

                    self.scan_button.configure(
                        state="normal"
                    )

                    archives_count = event["archives"]

                    if archives_count > 0:
                        if self.scan_archive_errors > 0:
                            self.log(
                                self.t("scan_incomplete")
                            )

                            messagebox.showwarning(
                                MEx_MTFC_ET_NAME,
                                f"{self.t('scan_incomplete')}\n\n"
                                f"{self.t('archive_error')} "
                                f"{self.scan_archive_errors}"
                            )

                        else:
                            candidate = self.scan_candidate_resources

                            saved = self.save_resource_catalog(
                                candidate
                            )

                            if saved:
                                self.resources = candidate
                                self.refresh_table()

                                self.log(
                                    self.t("scan_finished")
                                )

                                self.log(
                                    f"{self.t('resources_found')} "
                                    f"{len(self.resources)}"
                                )

                                if not self.resources:
                                    self.log(
                                        self.t("scan_empty")
                                    )

                                messagebox.showinfo(
                                    MEx_MTFC_ET_NAME,
                                    f"{self.t('scan_finished')}\n\n"
                                    f"{self.t('resources_found')} "
                                    f"{len(self.resources)}"
                                )

                            else:
                                self.log(
                                    f"{self.t('catalog_error')}"
                                )

                                messagebox.showwarning(
                                    MEx_MTFC_ET_NAME,
                                    self.t("catalog_error")
                                )

                    self.scan_candidate_resources = []

                elif event_type == "fatal_error":
                    self.scan_running = False

                    self.scan_button.configure(
                        state="normal"
                    )

                    self.scan_candidate_resources = []

                    self.log(
                        f"{self.t('scan_error')} "
                        f"{event['error']}"
                    )

                    messagebox.showerror(
                        MEx_MTFC_ET_NAME,
                        f"{self.t('scan_error')}\n"
                        f"{event['error']}"
                    )

                elif event_type == "export_progress":
                    self.log(
                        f"[{event['number']}/{event['total']}] "
                        f"{event['path']}"
                    )

                elif event_type == "export_finished":
                    self.export_running = False

                    self.export_button.configure(
                        state="normal"
                    )

                    self.log(self.t("export_finished"))

                    self.log(
                        f"{self.t('exported_count')} "
                        f"{event['exported']}"
                    )

                    self.log(
                        f"{self.t('export_location')} "
                        f"{event['folder']}"
                    )

                    if event["errors"]:
                        self.log(
                            f"{self.t('export_error')} "
                            f"{len(event['errors'])}"
                        )

                        for error in event["errors"]:
                            self.log(error)

                    message = (
                        f"{self.t('export_finished')}\n\n"
                        f"{self.t('exported_count')} "
                        f"{event['exported']}\n\n"
                        f"{self.t('export_location')}\n"
                        f"{event['folder']}"
                    )

                    if event["errors"]:
                        message += (
                            f"\n\nErrors: "
                            f"{len(event['errors'])}"
                        )

                    messagebox.showinfo(
                        MEx_MTFC_ET_NAME,
                        message
                    )

                elif event_type == "export_fatal_error":
                    self.export_running = False

                    self.export_button.configure(
                        state="normal"
                    )

                    self.log(
                        f"{self.t('export_error')} "
                        f"{event['error']}"
                    )

                    messagebox.showerror(
                        MEx_MTFC_ET_NAME,
                        f"{self.t('export_error')}\n"
                        f"{event['error']}"
                    )

                elif event_type == "preview_ready":
                    self.preview_running = False

                    self.play_button.configure(
                        state="normal"
                    )

                    self.open_external_player(
                        event["path"]
                    )

                elif event_type == "preview_error":
                    self.preview_running = False

                    self.play_button.configure(
                        state="normal"
                    )

                    self.log(
                        f"{self.t('preview_error')} "
                        f"{event['error']}"
                    )

                    messagebox.showerror(
                        MEx_MTFC_ET_NAME,
                        f"{self.t('preview_error')}\n\n"
                        f"{event['error']}"
                    )

        except queue.Empty:
            pass

        if not self.closing:
            self.root.after(
                100,
                self.process_queue
            )

    # ---------------------------------------------------------
    # ЗАКРЫТИЕ ПРОГРАММЫ
    # ---------------------------------------------------------

    def on_close(self):
        if self.closing:
            return

        self.closing = True

        self.save_settings()

        # Предпрослушивание работает в отдельном потоке. Дожидаемся его
        # завершения, иначе он может создать временный файл уже после очистки.
        if self.preview_thread and self.preview_thread.is_alive():
            self.preview_thread.join()

        self.cleanup_session_preview_files()

        # Удаляем также пустые каталоги кэша текущей сессии.
        try:
            if self.preview_directory.exists():
                shutil.rmtree(self.preview_directory)
        except OSError:
            pass

        self.root.destroy()


def main():
    root = tk.Tk()

    MEx_MTFC_ET_instance = MEx_MTFC_ET(root)

    root.mainloop()


if __name__ == "__main__":
    main()