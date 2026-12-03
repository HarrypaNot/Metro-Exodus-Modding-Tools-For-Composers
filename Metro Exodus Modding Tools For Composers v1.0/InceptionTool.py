
import os
import sys
import json
import shutil
import threading
import traceback
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# ------------------------------------------------------------
# Подключение библиотеки metro_vfx.py
# ------------------------------------------------------------

SCRIPT_DIR = Path(__file__).resolve().parent

for candidate in (
    SCRIPT_DIR,
    SCRIPT_DIR / "CobaltMetroModTools",
    SCRIPT_DIR.parent / "CobaltMetroModTools",
):
    if candidate.exists() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

try:
    import metro_vfx
except ImportError:
    metro_vfx = None


APP_NAME = "Metro Exodus Modding Tools For Composers - Inception tool v1.0"
APP_SHORT_NAME = "MEx_MTFC_IT"
MEx_MTFC_IT_AUTHOR = "by HarrypaNot Production"
APPDATA_DIR = Path(
    os.environ.get("APPDATA")
    or (Path.home() / "AppData" / "Roaming")
)
SETTINGS_FILE = APPDATA_DIR / "MEx_MTFC_ET" / "settings.json"
BACKUP_DIR = SCRIPT_DIR / ".metro_mod_backups"
BUILD_DIR = SCRIPT_DIR / "Built_Mods"


TEXTS = {
    "ru": {
        "title": "Metro Exodus Modding Tools For Composers - Inception tool",
        "game": "Папка игры:",
        "exported": "Exported_Resources:",
        "converted": "Converted_Resources:",
        "output": "Папка сборки:",
        "browse": "Обзор",
        "build": "Собрать мод",
        "install": "Установить мод в игру",
        "restore": "Восстановить оригинальные файлы",
        "language": "Язык",
        "theme": "Тема",
        "dark": "Тёмная",
        "light": "Светлая",
        "log": "Журнал",
        "ready": "Готово к работе.",
        "missing_library": "Не найден metro_vfx.py. Положи его рядом с программой или в CobaltMetroModTools.",
        "select_game": "Укажи папку игры.",
        "select_exported": "Не найдена папка Exported_Resources.",
        "select_converted": "Не найдена папка Converted_Resources.",
        "select_output": "Укажи папку для сборки.",
        "building": "Сборка началась...",
        "build_done": "Сборка завершена.",
        "build_failed": "Ошибка сборки.",
        "installing": "Установка...",
        "install_done": "Мод установлен. Резервные копии сохранены.",
        "install_failed": "Ошибка установки.",
        "restoring": "Восстановление...",
        "restore_done": "Восстановление завершено.",
        "restore_none": "Не найдены резервные копии для восстановления.",
        "restore_failed": "Ошибка восстановления.",
        "confirm_install": "Установить собранные файлы в папку игры?",
        "confirm_restore": "Восстановить оригинальные файлы игры?",
        "no_mods": "Сначала собери мод.",
        "no_archives": "Не удалось найти игровые .vfx архивы.",
        "no_replacements": "Не найдено файлов для замены.",
        "ambiguous": "Неоднозначное соответствие",
        "skipped": "Пропущено",
        "warning": "Предупреждение",
        "error": "Ошибка",
        "success": "Успешно",
        "choose_folder": "Выбери папку",
        "found": "Найдено",
        "files": "файлов",
        "archive": "Архив",
        "created": "Создано",
        "backup": "Резервная копия",
        "no_backup": "Оригинальный файл отсутствовал — будет удалён при восстановлении.",
        "package_exists": "Архив уже содержит пакет с именем",
        "package_exists_detail": "Сборка остановлена, чтобы не повредить существующий пакет.",
        "invalid_structure": "Не удалось определить структуру Exported_Resources.",
        "missing_vfx": "Не найден соответствующий VFX-архив",
        "duplicate_converted": "В Converted_Resources найдено несколько файлов с одинаковым именем.",
        "no_matching_files": "Нет подходящих файлов для архива",
        "install_no_manifest": "Нет информации о собранных модах.",
        "restore_success": "Восстановлен",
        "restore_removed": "Удалён установленный файл",
        "done": "Готово.",
        "converted_scan": "В Converted_Resources найдено файлов",
        "converted_not_found": "нет соответствующего файла в Converted_Resources",
        "multiple_archives": "найдено несколько",
        "matches_count": "совпадений",
        "entries_count": "записей",
        "duplicate_path": "повторный путь",
        "path_not_found": "путь не найден в VFX",
        "path_resolved": "Путь сопоставлен",
        "read_error": "не удалось прочитать",
        "restore_error": "ошибка восстановления",
        "backup_folder_removed": "Папка .metro_mod_backups удалена после успешного восстановления.",
    },
    "en": {
        "title": "Metro Exodus Modding Tools For Composers - Inception tool",
        "game": "Game folder:",
        "exported": "Exported_Resources:",
        "converted": "Converted_Resources:",
        "output": "Build folder:",
        "browse": "Browse",
        "build": "Build mod",
        "install": "Install mod into game",
        "restore": "Restore original files",
        "language": "Language",
        "theme": "Theme",
        "dark": "Dark",
        "light": "Light",
        "log": "Log",
        "ready": "Ready.",
        "missing_library": "metro_vfx.py not found. Put it beside this program or in CobaltMetroModTools.",
        "select_game": "Select the game folder.",
        "select_exported": "Exported_Resources folder not found.",
        "select_converted": "Converted_Resources folder not found.",
        "select_output": "Select an output folder.",
        "building": "Building...",
        "build_done": "Build completed.",
        "build_failed": "Build failed.",
        "installing": "Installing...",
        "install_done": "Mod installed. Backups have been saved.",
        "install_failed": "Installation failed.",
        "restoring": "Restoring...",
        "restore_done": "Restoration completed.",
        "restore_none": "No backups found.",
        "restore_failed": "Restoration failed.",
        "confirm_install": "Install built files into the game folder?",
        "confirm_restore": "Restore original game files?",
        "no_mods": "Build a mod first.",
        "no_archives": "No game .vfx archives found.",
        "no_replacements": "No replacement files found.",
        "ambiguous": "Ambiguous match",
        "skipped": "Skipped",
        "warning": "Warning",
        "error": "Error",
        "success": "Success",
        "choose_folder": "Choose folder",
        "found": "Found",
        "files": "files",
        "archive": "Archive",
        "created": "Created",
        "backup": "Backup",
        "no_backup": "Original file did not exist — it will be removed during restoration.",
        "package_exists": "The archive already contains a package named",
        "package_exists_detail": "Build stopped to avoid damaging the existing package.",
        "invalid_structure": "Could not determine Exported_Resources structure.",
        "missing_vfx": "Matching VFX archive not found",
        "duplicate_converted": "Multiple files with the same name found in Converted_Resources.",
        "no_matching_files": "No matching files for archive",
        "install_no_manifest": "No information about built mods.",
        "restore_success": "Restored",
        "restore_removed": "Removed installed file",
        "done": "Done.",
        "converted_scan": "Files found in Converted_Resources",
        "converted_not_found": "no matching file in Converted_Resources",
        "multiple_archives": "multiple archives found",
        "matches_count": "matches",
        "entries_count": "entries",
        "duplicate_path": "duplicate path",
        "path_not_found": "path not found in VFX",
        "path_resolved": "Path resolved",
        "read_error": "could not read",
        "restore_error": "restoration error",
        "backup_folder_removed": "The .metro_mod_backups folder was removed after successful restoration.",
    },
}


class MEx_MTFC_IT:
    def __init__(self, root):
        self.root = root
        self.config = self.load_config()
        self.lang = self.config.get("language", "ru")
        self.theme = self.config.get("theme", "dark")

        self.root.title(APP_NAME)
        self.root.geometry("940x720")
        self.root.minsize(760, 600)

        self.vars = {
            "game_dir": tk.StringVar(value=self.config.get("game_path", "")),
            "exported_dir": tk.StringVar(value=self.config.get("output_path", "")),
            "converted_dir": tk.StringVar(value=self.config.get("converted_dir", "")),
            "output_dir": tk.StringVar(value=str(BUILD_DIR)),
        }

        self.busy = False
        self.build_manifest_path = None

        self.setup_style()
        self.create_widgets()
        self.apply_language()
        self.log(self.t("ready"))

    def t(self, key):
        return TEXTS[self.lang].get(key, key)

    def load_config(self):
        try:
            with SETTINGS_FILE.open("r", encoding="utf-8-sig") as f:
                data = json.load(f)
            tools_dir = Path(data.get("tools_path", "")).expanduser()
            exported_dir = Path(data.get("output_path", "")).expanduser()
            converted_candidates = (
                tools_dir / "Converted_Resources",
                tools_dir / "Converted",
                tools_dir.parent / "Converted_Resources",
                exported_dir.parent / "Converted_Resources",
                SCRIPT_DIR / "Converted_Resources",
            )
            converted_dir = next(
                (str(p) for p in converted_candidates if p.is_dir()),
                str(converted_candidates[0]),
            )
            return {
                **data,
                "language": data.get("language", "ru")
                    if data.get("language") in ("ru", "en") else "ru",
                "theme": data.get("theme", "dark")
                    if data.get("theme") in ("dark", "light") else "dark",
                "converted_dir": converted_dir,
            }
        except FileNotFoundError:
            raise RuntimeError(
                f"Не найден файл настроек предыдущей программы: {SETTINGS_FILE}"
            )
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Не удалось прочитать settings.json: {exc}")

    def save_config(self):
        # Обновляем только язык и тему, сохраняя остальные параметры предыдущей программы.
        try:
            with SETTINGS_FILE.open("r", encoding="utf-8-sig") as f:
                data = json.load(f)
            data["language"] = self.lang
            data["theme"] = self.theme
            with SETTINGS_FILE.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self.config.update(data)
        except Exception as exc:
            self.log(f"Config save error: {exc}")

    def setup_style(self):
        self.colors = (
            {
                "bg": "#202124",
                "panel": "#292a2d",
                "field": "#35363a",
                "fg": "#eeeeee",
                "muted": "#b5b5b5",
                "accent": "#4b91e2",
                "button": "#3a3b3f",
                "border": "#48494d",
            }
            if self.theme == "dark"
            else {
                "bg": "#f0f1f3",
                "panel": "#ffffff",
                "field": "#ffffff",
                "fg": "#202124",
                "muted": "#555555",
                "accent": "#2878c7",
                "button": "#e4e6e9",
                "border": "#c7c9cd",
            }
        )

        c = self.colors
        self.root.configure(bg=c["bg"])

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            ".",
            background=c["bg"],
            foreground=c["fg"],
            fieldbackground=c["field"],
            bordercolor=c["border"],
            troughcolor=c["panel"],
            focuscolor=c["accent"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "TFrame",
            background=c["bg"],
        )
        style.configure(
            "Panel.TFrame",
            background=c["panel"],
        )
        style.configure(
            "TLabel",
            background=c["bg"],
            foreground=c["fg"],
        )
        style.configure(
            "Panel.TLabel",
            background=c["panel"],
            foreground=c["fg"],
        )
        style.configure(
            "TButton",
            background=c["button"],
            foreground=c["fg"],
            padding=(10, 7),
        )
        style.map(
            "TButton",
            background=[("active", c["accent"])],
            foreground=[("active", "#ffffff")],
        )
        style.configure(
            "Accent.TButton",
            background=c["accent"],
            foreground="#ffffff",
            padding=(12, 10),
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#357ac5")],
        )
        style.configure(
            "TEntry",
            fieldbackground=c["field"],
            foreground=c["fg"],
            insertcolor=c["fg"],
            padding=6,
        )
        style.configure(
            "TCombobox",
            fieldbackground=c["field"],
            foreground=c["fg"],
            padding=5,
        )
        style.configure(
            "TSeparator",
            background=c["border"],
        )

    def create_widgets(self):
        self.main = ttk.Frame(self.root, padding=16)
        self.main.pack(fill="both", expand=True)

        self.header = ttk.Frame(self.main)
        self.header.pack(fill="x", pady=(0, 15))

        self.title_label = ttk.Label(
            self.header,
            text=APP_NAME,
            font=("Segoe UI", 17, "bold"),
        )
        self.title_label.pack(side="left")

        self.language_button = ttk.Button(
            self.header,
            text="RU / EN",
            command=self.toggle_language,
        )
        self.language_button.pack(side="right", padx=(8, 0))

        self.theme_button = ttk.Button(
            self.header,
            text="☾",
            command=self.toggle_theme,
        )
        self.theme_button.pack(side="right")

        # Все рабочие пути загружаются автоматически из settings.json.
        self.path_widgets = {}

        ttk.Separator(self.main).pack(fill="x", pady=10)

        self.actions_frame = ttk.Frame(self.main)
        self.actions_frame.pack(fill="x", pady=8)

        self.build_button = ttk.Button(
            self.actions_frame,
            text=self.t("build"),
            style="Accent.TButton",
            command=self.start_build,
        )
        self.build_button.pack(fill="x", pady=5)

        self.install_button = ttk.Button(
            self.actions_frame,
            text=self.t("install"),
            command=self.start_install,
        )
        self.install_button.pack(fill="x", pady=5)

        self.restore_button = ttk.Button(
            self.actions_frame,
            text=self.t("restore"),
            command=self.start_restore,
        )
        self.restore_button.pack(fill="x", pady=5)

        ttk.Separator(self.main).pack(fill="x", pady=10)

        self.log_label = ttk.Label(
            self.main,
            text=self.t("log"),
            font=("Segoe UI", 11, "bold"),
        )
        self.log_label.pack(anchor="w", pady=(0, 6))

        self.log_frame = ttk.Frame(self.main)
        self.log_frame.pack(fill="both", expand=True)

        self.log_text = tk.Text(
            self.log_frame,
            wrap="word",
            font=("Consolas", 9),
            relief="flat",
            padx=10,
            pady=10,
            height=15,
        )
        self.log_text.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            self.log_frame,
            orient="vertical",
            command=self.log_text.yview,
        )
        scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=scrollbar.set)

        self.apply_log_theme()

    def apply_log_theme(self):
        c = self.colors
        self.log_text.configure(
            bg=c["field"],
            fg=c["fg"],
            insertbackground=c["fg"],
            selectbackground=c["accent"],
        )

    def apply_language(self):
        self.root.title(self.t("title"))

        self.build_button.configure(text=self.t("build"))
        self.install_button.configure(text=self.t("install"))
        self.restore_button.configure(text=self.t("restore"))
        self.log_label.configure(text=self.t("log"))

        self.language_button.configure(
            text="RU" if self.lang == "en" else "EN"
        )
        self.theme_button.configure(
            text="☀" if self.theme == "dark" else "☾"
        )

    def toggle_language(self):
        self.lang = "en" if self.lang == "ru" else "ru"
        self.apply_language()
        self.save_config()

    def toggle_theme(self):
        self.theme = "light" if self.theme == "dark" else "dark"
        self.setup_style()
        self.apply_log_theme()
        self.apply_language()
        self.save_config()

    def browse_folder(self, key):
        selected = filedialog.askdirectory(
            title=self.t("choose_folder"),
            initialdir=self.vars[key].get() or str(SCRIPT_DIR),
        )
        if selected:
            self.vars[key].set(selected)
            self.save_config()

    def log(self, message):
        def append():
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_text.insert("end", f"[{timestamp}] {message}\n")
            self.log_text.see("end")
        self.root.after(0, append)

    def show_error(self, message):
        self.root.after(
            0,
            lambda: messagebox.showerror(self.t("error"), str(message))
        )

    def show_info(self, message):
        self.root.after(
            0,
            lambda: messagebox.showinfo(self.t("success"), str(message))
        )

    def set_busy(self, busy):
        self.busy = busy

        def update():
            state = "disabled" if busy else "normal"
            self.build_button.configure(state=state)
            self.install_button.configure(state=state)
            self.restore_button.configure(state=state)

        self.root.after(0, update)

    def run_thread(self, target):
        if self.busy:
            return

        self.save_config()
        self.set_busy(True)

        def worker():
            try:
                target()
            except Exception as exc:
                self.log(f"{self.t('error')}: {exc}")
                self.log(traceback.format_exc())
                self.show_error(exc)
            finally:
                self.set_busy(False)

        threading.Thread(target=worker, daemon=True).start()

    # --------------------------------------------------------
    # Проверка путей и структуры
    # --------------------------------------------------------

    def validate_paths(self, need_game=True):
        if metro_vfx is None:
            raise RuntimeError(self.t("missing_library"))

        game_value = self.vars["game_dir"].get().strip()
        exported_value = self.vars["exported_dir"].get().strip()
        converted_value = self.vars["converted_dir"].get().strip()
        game_dir = Path(game_value).expanduser() if game_value else Path()
        exported_dir = Path(exported_value).expanduser() if exported_value else Path()
        converted_dir = Path(converted_value).expanduser() if converted_value else Path()
        output_dir = BUILD_DIR

        if need_game and (not game_value or not game_dir.exists() or not game_dir.is_dir()):
            raise RuntimeError(self.t("select_game"))

        if not exported_value or not exported_dir.exists() or not exported_dir.is_dir():
            raise RuntimeError(self.t("select_exported"))

        if not converted_value or not converted_dir.exists() or not converted_dir.is_dir():
            raise RuntimeError(self.t("select_converted"))

        output_dir.mkdir(parents=True, exist_ok=True)

        return game_dir, exported_dir, converted_dir, output_dir

    def find_game_archives(self, game_dir):
        archives = {}

        for path in game_dir.rglob("*.vfx"):
            if path.is_file():
                key = path.stem.lower()
                archives.setdefault(key, []).append(path)

        return archives

    def find_converted_files(self, converted_dir):
        """
        Рекурсивно индексирует все файлы Converted_Resources, включая вложенные
        каталоги. Ранее использовался iterdir(), поэтому учитывался только
        верхний уровень папки и большая часть ресурсов могла пропускаться.
        """
        result = {}

        for path in converted_dir.rglob("*"):
            if not path.is_file():
                continue
            result.setdefault(path.name.casefold(), []).append(path)

        total = sum(len(paths) for paths in result.values())
        self.log(f"{self.t('converted_scan')}: {total}")

        return result

    @staticmethod
    def normalize_relative_path(path_value):
        return "/".join(
            part.strip().casefold()
            for part in str(path_value).replace("\\\\", "/").replace("\\", "/").split("/")
            if part.strip()
        )

    def select_converted_match(self, exported_file, converted_matches, converted_dir):
        """
        Если одинаковые имена встречаются в разных подпапках, сначала ищем
        файл с тем же относительным путём, затем совпадающий путь-суффикс.
        Это предотвращает ложные дубликаты при одинаковых именах файлов.
        """
        if len(converted_matches) <= 1:
            return converted_matches

        exported_relative = self.normalize_relative_path(
            exported_file.relative_to(Path(self.vars["exported_dir"].get()).expanduser())
        )

        exact = []
        suffix = []
        for candidate in converted_matches:
            candidate_relative = self.normalize_relative_path(
                candidate.relative_to(converted_dir)
            )
            if candidate_relative == exported_relative:
                exact.append(candidate)
            elif (
                candidate_relative.endswith("/" + exported_relative)
                or exported_relative.endswith("/" + candidate_relative)
            ):
                suffix.append(candidate)

        if len(exact) == 1:
            return exact
        if len(suffix) == 1:
            return suffix
        if exact:
            return exact
        if suffix:
            return suffix
        return converted_matches

    # --------------------------------------------------------
    # Определение структуры Exported_Resources
    #
    # Поддерживается структура:
    # Exported_Resources/content/content/sounds.ru/intro.vba
    #
    # Первый уровень — группа экспорта.
    # Второй уровень — имя игрового архива без .vfx.
    # Остальной путь — путь ресурса внутри архива.
    # --------------------------------------------------------

    def discover_export_archives(self, exported_dir):
        """
        Загружает точное соответствие ресурсов игровым архивам из
        Exported_Resources_Metadata.txt. Метаданные создаются экспортёром
        и являются источником истины для archive/internal_path.
        """
        metadata_path = exported_dir / "Exported_Resources_Metadata.txt"
        if not metadata_path.is_file():
            raise RuntimeError(
                f"Не найден файл метаданных экспорта: {metadata_path}"
            )

        try:
            raw_text = metadata_path.read_text(encoding="utf-8-sig")
            # Не привязываемся к точному оформлению первой строки:
            # допускаем BOM, пробелы и дополнительные строки до JSON.
            json_start = raw_text.find("{")
            if json_start < 0:
                raise ValueError("В файле не найден JSON-объект (символ '{').")
            metadata = json.loads(raw_text[json_start:])
        except Exception as exc:
            raise RuntimeError(
                f"Не удалось прочитать Exported_Resources_Metadata.txt: {exc}"
            ) from exc

        if metadata.get("format") != "MEX_MTFC_ET_EXPORT_V1":
            raise RuntimeError("Версия формата файла метаданных не поддерживается.")

        resources = metadata.get("resources")
        if not isinstance(resources, list) or not resources:
            raise RuntimeError("В Exported_Resources_Metadata.txt нет списка resources.")

        result = {}
        missing_exported = []

        for item in resources:
            if not isinstance(item, dict):
                continue

            archive_file = str(item.get("archive", "")).strip()
            exported_relative = str(item.get("exported_path", "")).strip()
            internal_path = str(item.get("internal_path", "")).strip()

            if not archive_file or not exported_relative or not internal_path:
                continue

            # exported_path в метаданных задан относительно Exported_Resources.
            exported_file = exported_dir.joinpath(
                *exported_relative.replace("\\", "/").split("/")
            )
            if not exported_file.is_file():
                missing_exported.append(exported_relative)
                continue

            archive_name = Path(archive_file).stem
            archive_key = archive_name.casefold()
            group = result.setdefault(archive_key, {
                "name": archive_name,
                "archive_file": archive_file,
                "files": [],
            })
            group["files"].append((exported_file, internal_path))

        if missing_exported:
            self.log(
                "Не найдены экспортированные файлы из метаданных: "
                + ", ".join(missing_exported[:10])
                + (f" (и ещё {len(missing_exported) - 10})" if len(missing_exported) > 10 else "")
            )

        return result

    # --------------------------------------------------------
    # Сборка
    # --------------------------------------------------------

    def start_build(self):
        self.run_thread(self.build_mod)

    def build_mod(self):
        game_dir, exported_dir, converted_dir, output_dir = (
            self.validate_paths(need_game=True)
        )

        self.log(self.t("building"))

        archive_groups = self.discover_export_archives(exported_dir)
        converted = self.find_converted_files(converted_dir)
        game_archives = self.find_game_archives(game_dir)

        if not archive_groups:
            raise RuntimeError(self.t("invalid_structure"))

        if not converted:
            raise RuntimeError(self.t("no_replacements"))

        if not game_archives:
            raise RuntimeError(self.t("no_archives"))

        build_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        build_root = output_dir / f"MEx_MTFC_IT_{build_time}"
        build_root.mkdir(parents=True, exist_ok=True)

        built_archives = []
        total_replacements = 0

        for archive_key, archive_info in archive_groups.items():
            archive_name = archive_info["name"]
            self.log(f"\n{self.t('archive')}: {archive_name}")

            matching_archives = game_archives.get(archive_key, [])

            if not matching_archives:
                self.log(
                    f"{self.t('warning')}: "
                    f"{self.t('missing_vfx')}: {archive_name}.vfx"
                )
                continue

            if len(matching_archives) > 1:
                locations = ", ".join(str(p) for p in matching_archives)
                self.log(
                    f"{self.t('warning')}: {self.t('multiple_archives')} "
                    f"{archive_name}.vfx: {locations}"
                )
                self.log(f"{self.t('skipped')}: {archive_name}")
                continue

            vfx_path = matching_archives[0]

            try:
                vfx = metro_vfx.Vfx.parse(str(vfx_path))
            except Exception as exc:
                self.log(f"{self.t('error')}: {vfx_path}: {exc}")
                continue

            pak_name = f"{archive_name}_99.vfs0"

            # Нельзя пересобирать существующий _99.vfs0:
            # build_patch перезаписывает содержимое пакета.
            existing_package = vfx.pak_index(pak_name)
            if existing_package is not None:
                self.log(
                    f"{self.t('warning')}: {self.t('package_exists')} "
                    f"{pak_name}. {self.t('package_exists_detail')}"
                )
                continue

            replacements = {}
            seen_internal_paths = set()

            for exported_file, internal_path in archive_info["files"]:
                filename_key = exported_file.name.casefold()
                converted_matches = converted.get(filename_key, [])
                converted_matches = self.select_converted_match(
                    exported_file, converted_matches, converted_dir
                )

                if not converted_matches:
                    self.log(
                        f"{self.t('skipped')}: "
                        f"{exported_file.name} — {self.t('converted_not_found')}"
                    )
                    continue

                if len(converted_matches) > 1:
                    self.log(
                        f"{self.t('warning')}: {self.t('duplicate_converted')} "
                        f"{exported_file.name}; "
                        + ", ".join(str(p.relative_to(converted_dir)) for p in converted_matches[:5])
                    )
                    continue

                
                # Нормализация путей для корректного сравнения
                # с Entry.path из metro_vfx.py.
                def normalize_vfx_path(value):
                    parts = [
                        part.strip()
                        for part in str(value).replace("/", "\\").split("\\")
                        if part.strip()
                    ]
                    return "\\".join(parts).casefold()

                metadata_path = str(internal_path).strip()
                normalized_path = normalize_vfx_path(metadata_path)

                # Сначала ищем точное совпадение.
                entries = [
                    entry for entry in vfx.entries
                    if entry.is_file
                    and normalize_vfx_path(entry.path) == normalized_path
                ]

                # Если точного совпадения нет, проверяем
                # вариант с дополнительным или отсутствующим корнем.
                if not entries:
                    suffix_matches = [
                        entry for entry in vfx.entries
                        if entry.is_file
                        and (
                            normalize_vfx_path(entry.path).endswith(
                                "\\" + normalized_path
                            )
                            or normalized_path.endswith(
                                "\\" + normalize_vfx_path(entry.path)
                            )
                        )
                    ]

                    if len(suffix_matches) == 1:
                        entries = suffix_matches
                        self.log(
                            f"{self.t('path_resolved')}: {metadata_path} -> "
                            f"{entries[0].path}"
                        )

                    elif len(suffix_matches) > 1:
                        self.log(
                            f"{self.t('warning')}: "
                            f"{self.t('ambiguous')}: {metadata_path}; "
                            f"{self.t('matches_count')}: {len(suffix_matches)}"
                        )
                        continue

                # Если ресурс не найден, пропускаем его.
                if not entries:
                    self.log(
                        f"{self.t('skipped')}: "
                        f"{self.t('path_not_found')}: {metadata_path}"
                    )
                    continue

                # Не допускаем неоднозначных записей.
                if len(entries) != 1:
                    self.log(
                        f"{self.t('warning')}: "
                        f"{self.t('ambiguous')}: {metadata_path}; "
                        f"{self.t('entries_count')}: {len(entries)}"
                    )
                    continue

                # Используем настоящий путь из библиотеки.
                internal_path = entries[0].path
                internal_key = normalize_vfx_path(internal_path)

                # Защита от повторной обработки.
                if internal_key in seen_internal_paths:
                    self.log(
                        f"{self.t('warning')}: "
                        f"{self.t('duplicate_path')} {internal_path}"
                    )
                    continue

                seen_internal_paths.add(internal_key)


                replacement_file = converted_matches[0]

                try:
                    data = replacement_file.read_bytes()
                except Exception as exc:
                    self.log(
                        f"{self.t('error')}: "
                        f"{replacement_file}: {exc}"
                    )
                    continue

                # Keep one replacement payload per path. build_patch updates
                # every VFX entry that has this exact path, including duplicates.
                replacements[internal_path] = data
                self.log(
                    f"  + {internal_path} "
                    f"({len(data):,} bytes; записей: {len(entries)})"
                )

            if not replacements:
                self.log(
                    f"{self.t('warning')}: "
                    f"{self.t('no_matching_files')} {archive_name}"
                )
                continue

            try:
                new_vfx, new_vfs = metro_vfx.build_patch(
                    vfx,
                    replacements,
                    pak_name=pak_name,
                )

                archive_output = build_root / archive_name
                archive_output.mkdir(parents=True, exist_ok=True)

                vfx_output = archive_output / vfx_path.name
                vfs_output = archive_output / pak_name

                vfx_output.write_bytes(new_vfx)
                vfs_output.write_bytes(new_vfs)

                built_archives.append({
                    "archive": archive_name,
                    "source_vfx": str(vfx_path),
                    "output_vfx": str(vfx_output),
                    "output_vfs": str(vfs_output),
                    "replacement_count": len(replacements),
                })

                total_replacements += len(replacements)

                self.log(
                    f"{self.t('created')}: {vfx_output}"
                )
                self.log(
                    f"{self.t('created')}: {vfs_output}"
                )
                self.log(
                    f"{self.t('found')}: "
                    f"{len(replacements)} {self.t('files')}"
                )

            except Exception as exc:
                self.log(
                    f"{self.t('error')}: "
                    f"{archive_name}: {exc}"
                )
                continue

        if not built_archives:
            raise RuntimeError(self.t("no_matching_files"))

        manifest = {
            "created": datetime.now().isoformat(),
            "game_dir": str(game_dir.resolve()),
            "build_dir": str(build_root.resolve()),
            "archives": built_archives,
        }

        manifest_path = build_root / "build_manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        self.build_manifest_path = manifest_path

        self.log("")
        self.log(
            f"{self.t('build_done')} "
            f"{self.t('found')}: {total_replacements} {self.t('files')}"
        )
        self.log(f"Build: {build_root}")
        self.show_info(
            f"{self.t('build_done')}\n"
            f"{self.t('found')}: {total_replacements} {self.t('files')}\n"
            f"{build_root}"
        )

    # --------------------------------------------------------
    # Установка
    # --------------------------------------------------------

    def start_install(self):
        if self.busy:
            return

        if not messagebox.askyesno(
            self.t("install"),
            self.t("confirm_install"),
        ):
            return

        self.run_thread(self.install_mod)

    def get_latest_manifest(self, output_dir):
        manifests = list(output_dir.glob("MEx_MTFC_IT_*/build_manifest.json"))
        if not manifests:
            return None

        manifests.sort(
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        return manifests[0]

    def install_mod(self):
        game_dir, _exported, _converted, output_dir = (
            self.validate_paths(need_game=True)
        )

        manifest_path = self.get_latest_manifest(output_dir)

        if manifest_path is None:
            raise RuntimeError(self.t("no_mods"))

        manifest = json.loads(
            manifest_path.read_text(encoding="utf-8")
        )

        backup_root = BACKUP_DIR / datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_root.mkdir(parents=True, exist_ok=True)

        install_records = []

        self.log(self.t("installing"))

        for archive in manifest.get("archives", []):
            for key in ("output_vfx", "output_vfs"):
                source = Path(archive[key])

                if not source.exists():
                    self.log(
                        f"{self.t('warning')}: "
                        f"не найден собранный файл {source}"
                    )
                    continue

                if key == "output_vfx":
                    destination = Path(archive["source_vfx"])
                else:
                    source_vfx = Path(archive["source_vfx"])
                    destination = source_vfx.parent / source.name

                if not destination.parent.exists():
                    destination.parent.mkdir(parents=True, exist_ok=True)

                existed = destination.exists()
                backup_path = None

                if existed:
                    relative = destination.relative_to(game_dir)
                    backup_path = backup_root / relative
                    backup_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(destination, backup_path)
                    self.log(
                        f"{self.t('backup')}: {backup_path}"
                    )
                else:
                    self.log(
                        f"{self.t('no_backup')} {destination}"
                    )

                temporary = destination.with_name(
                    destination.name + ".metro_mod_tmp"
                )

                shutil.copy2(source, temporary)
                os.replace(temporary, destination)

                install_records.append({
                    "destination": str(destination),
                    "existed_before": existed,
                    "backup": str(backup_path) if backup_path else None,
                })

                self.log(f"Installed: {destination}")

        if not install_records:
            raise RuntimeError(self.t("no_mods"))

        install_manifest = {
            "created": datetime.now().isoformat(),
            "game_dir": str(game_dir.resolve()),
            "records": install_records,
        }

        backup_root.mkdir(parents=True, exist_ok=True)
        (backup_root / "install_manifest.json").write_text(
            json.dumps(install_manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        self.log(self.t("install_done"))
        self.show_info(
            f"{self.t('install_done')}\n{backup_root}"
        )

    # --------------------------------------------------------
    # Восстановление
    # --------------------------------------------------------

    def start_restore(self):
        if self.busy:
            return

        if not messagebox.askyesno(
            self.t("restore"),
            self.t("confirm_restore"),
        ):
            return

        self.run_thread(self.restore_mod)

    def restore_mod(self):
        game_dir = Path(self.vars["game_dir"].get()).expanduser()

        if not game_dir.exists() or not game_dir.is_dir():
            raise RuntimeError(self.t("select_game"))

        backup_root = BACKUP_DIR
        if not backup_root.exists():
            raise RuntimeError(self.t("restore_none"))

        manifests = list(backup_root.glob("*/install_manifest.json"))
        if not manifests:
            raise RuntimeError(self.t("restore_none"))

        # Восстанавливаем все установки от самой новой к самой старой.
        # В результате игра возвращается к состоянию до первой установки.
        manifests.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        self.log(self.t("restoring"))
        all_restored = True

        for manifest_path in manifests:
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception as exc:
                all_restored = False
                self.log(f"{self.t('error')}: не удалось прочитать {manifest_path}: {exc}")
                continue

            session_restored = True
            records = manifest.get("records", [])

            for record in reversed(records):
                try:
                    destination = Path(record["destination"])
                    if record.get("existed_before"):
                        backup_value = record.get("backup")
                        if not backup_value:
                            raise RuntimeError(f"Не указан путь резервной копии: {destination}")
                        backup = Path(backup_value)
                        if not backup.is_file():
                            raise FileNotFoundError(f"Резервная копия не найдена: {backup}")

                        destination.parent.mkdir(parents=True, exist_ok=True)
                        temporary = destination.with_name(destination.name + ".metro_restore_tmp")
                        shutil.copy2(backup, temporary)
                        os.replace(temporary, destination)
                        self.log(f"{self.t('restore_success')}: {destination}")
                    else:
                        if destination.exists():
                            destination.unlink()
                            self.log(f"{self.t('restore_removed')}: {destination}")
                except Exception as exc:
                    session_restored = False
                    self.log(f"{self.t('error')}: восстановление {record.get('destination', '?')}: {exc}")

            if session_restored:
                restored_marker = manifest_path.with_name("install_manifest.restored.json")
                try:
                    manifest_path.rename(restored_marker)
                except Exception as exc:
                    session_restored = False
                    self.log(f"{self.t('error')}: не удалось отметить восстановление: {exc}")

            if not session_restored:
                all_restored = False

        # Удаляем каталог резервных копий ТОЛЬКО если восстановлены
        # все найденные установки. При любой ошибке данные сохраняются.
        if all_restored:
            try:
                shutil.rmtree(backup_root)
                self.log(self.t("backup_folder_removed"))
            except Exception as exc:
                self.log(f"{self.t('error')}: {exc}")
                raise RuntimeError(
                    "Файлы восстановлены, но папку .metro_mod_backups удалить не удалось: "
                    f"{exc}"
                ) from exc
        else:
            raise RuntimeError(
                "Не все файлы удалось восстановить. Папка .metro_mod_backups сохранена "
                "для повторной попытки и ручного восстановления. Проверь журнал."
            )

        self.log(self.t("restore_done"))
        self.show_info(self.t("restore_done") + "\nПапка резервных копий удалена.")


def main():
    root = tk.Tk()
    try:
        app = MEx_MTFC_IT(root)
    except Exception as exc:
        messagebox.showerror(APP_NAME, str(exc))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
