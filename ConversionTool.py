import os
import re
import json
import shutil
import threading
import subprocess
import queue
from pathlib import Path
from datetime import datetime

import tkinter as tk
from tkinter import ttk, filedialog, messagebox


# ============================================================
# ОСНОВНЫЕ ПАРАМЕТРЫ
# ============================================================

APP_NAME = "Metro Exodus Modding Tools For Composers - Conversion tool"
APP_SHORT_NAME = "MEx_MTFC_CT"
APP_AUTHOR = "by HarrypaNot Production"
APP_VERSION = "1.0"

BASE_DIR = Path(__file__).resolve().parent
EXPORTED_DIR = BASE_DIR / "Exported_Resources"
CONVERTED_DIR = BASE_DIR / "Converted_Resources"
REPORTS_DIR = BASE_DIR / "Reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_EXTENSIONS = {
    ".ogg", ".oga", ".wav", ".wave", ".flac", ".mp3",
    ".aac", ".m4a", ".wma", ".opus", ".aiff", ".aif",
    ".wem", ".vba", ".mp2", ".ac3", ".at3", ".adx", ".hca"
}

CONTAINER_EXTENSIONS = {".bnk", ".fsb", ".awb", ".pck"}

# Общие настройки читаются из основного приложения MEx_MTFC_ET.
if os.name == "nt" and os.environ.get("APPDATA"):
    APP_DATA_DIR = Path(os.environ["APPDATA"]) / "MEx_MTFC_ET"
else:
    APP_DATA_DIR = Path.home() / ".config" / "MEx_MTFC_ET"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
SETTINGS_FILE = APP_DATA_DIR / "settings.json"

ORIGINAL_REPORT = REPORTS_DIR / "Original_Audio_Analysis.txt"
REPLACEMENT_REPORT = REPORTS_DIR / "Replacement_Audio_Analysis.txt"
COMPARISON_REPORT = REPORTS_DIR / "Audio_Comparison_Report.txt"
CONVERSION_REPORT = REPORTS_DIR / "Conversion_Report.txt"
FINAL_REPORT = REPORTS_DIR / "Final_Audio_Analysis.txt"
TWO_PASS_JSON = REPORTS_DIR / "Two_Pass_Conversion_Measurements.json"
ANALYSIS_CACHE_JSON = REPORTS_DIR / "Analysis_Cache.json"

AUTOMATIC_TRUE_PEAK = -0.2


# ============================================================
# ПЕРЕВОДЫ
# ============================================================

LANGUAGES = {
    "ru": {
        "project": "Проект",
        "original_analysis": "Анализ оригиналов",
        "matching": "Сопоставление",
        "replacement_analysis": "Анализ замен",
        "conversion": "Преобразование",
        "final_report": "Итоговый отчёт",
        "settings": "Настройки",
        "log": "Журнал",

        "language": "Язык интерфейса",
        "theme": "Тема оформления",
        "dark": "Тёмная",
        "light": "Светлая",

        "exported_folder": "Папка оригинальных ресурсов",
        "replacement_folder": "Папка пользовательских файлов",
        "ffmpeg": "FFmpeg",
        "ffprobe": "FFprobe",

        "browse": "Обзор",
        "save_settings": "Сохранить настройки",
        "scan_originals": "Сканировать оригиналы",
        "analyze_originals": "Анализировать",
        "project_guide": "Порядок работы:\n1. Нажмите «Сканировать оригиналы», чтобы найти аудиофайлы в папке Exported_Resources.\n2. Перейдите во вкладку «Анализ оригиналов» и нажмите «Анализировать».\n3. Во вкладке «Сопоставление» выберите папку с пользовательскими файлами.\n4. Проверьте результаты анализа замен и выполните преобразование.\n5. Сравните оригиналы, пользовательские и преобразованные файлы в итоговом отчёте.",
        "select_replacements": "Выбрать папку с заменами",
        "analyze_replacements": "Анализировать замены",
        "start_conversion": "Начать преобразование",
        "clear_log": "Очистить журнал",

        "original_file": "Оригинальный файл",
        "replacement_file": "Файл пользователя",
        "status": "Статус",
        "duration": "Длительность",
        "lufs": "Интегральная громкость (LUFS)",
        "true_peak": "Истинный пик (dBTP)",
        "lra": "Диапазон громкости (LRA, LU)",
        "sample_rate": "Частота дискретизации",
        "bit_depth": "Битность",
        "bitrate": "Битрейт",
        "channels": "Количество каналов",
        "codec": "Кодек",

        "not_scanned": "Не просканировано",
        "scanning": "Сканирование...",
        "analyzing": "Анализ...",
        "ready": "Готово",
        "matched": "Сопоставлен",
        "unmatched": "Не найден",
        "ambiguous": "Неоднозначное совпадение",
        "error": "Ошибка анализа",
        "not_analyzed": "Не анализировался",
        "converted": "Преобразован",
        "conversion_error": "Ошибка преобразования",

        "matching_info": (
            "Поместите пользовательские аудиофайлы в одну папку.\n"
            "Имя каждого файла должно совпадать с именем заменяемого "
            "оригинала. Расширение может отличаться.\n\n"
            "Сопоставление выполняется по имени файла без учета расширения. "
            "Ручное назначение файлов не предусмотрено."
        ),

        "no_originals": "В папке Exported_Resources не найдено аудиофайлов.",
        "folder_missing": "Не найдена папка Exported_Resources.",
        "no_replacement_files": "В выбранной папке не найдено аудиофайлов.",
        "scan_first": "Сначала необходимо просканировать оригинальные ресурсы.",
        "nothing_to_analyze": "Нет сопоставленных файлов для анализа.",
        "ffmpeg_missing": "Не удалось найти FFmpeg.",
        "ffprobe_missing": "Не удалось найти FFprobe.",
        "select_ffmpeg": "Укажите исполняемый файл FFmpeg.",
        "select_ffprobe": "Укажите исполняемый файл FFprobe.",
        "duplicate_warning": (
            "Обнаружены повторяющиеся имена. Такие файлы нельзя "
            "однозначно сопоставить. Проверьте имена файлов."
        ),

        "scan_complete": "Анализ оригинальных файлов завершён.",
        "replacement_scan_complete": "Анализ пользовательских файлов завершён.",
        "report_saved": "Отчёт сохранён:",
        "saved": "Настройки сохранены.",
        "log_app_started": "Приложение запущено.",
        "log_version": "Версия: {version}",
        "log_settings_error": "Ошибка сохранения настроек: {error}",
        "log_settings_refresh_error": "Не удалось обновить общие настройки: {error}",
        "log_replacements_found": "Найдено пользовательских аудиофайлов: {count}.",
        "log_missing_folder": "Папка не найдена: {path}",
        "log_original_scanned": "Найдено оригинальных файлов: {count}",
        "log_converted": "Преобразован и проанализирован файл: {filename}",
        "log_conversion_failed": "Ошибка преобразования файла {filename}: {error}",
        "log_conversion_finished": "Преобразование завершено. Успешно: {success}; ошибок: {failed}",
        "log_worker_error": "Ошибка фонового процесса: {error}",
        "log_matching_complete": "Автоматическое сопоставление завершено: {matched} / {total}",
        "log_start_replacement": "Начат анализ замен. Файлов: {count}.",
        "original_count": "Оригинальных файлов",
        "matched_count": "Сопоставлено",
        "unmatched_count": "Не найдено",
        "close_confirm": "Закрыть программу?",

        "conversion_info": (
            "Результатом преобразования будет файл "
            "OGG/Vorbis с расширением .vba\n\n"
            "Автоматический режим: LUFS берётся из соответствующего "
            "оригинала индивидуально для каждого файла. True Peak "
            "устанавливается в -0.2 dBTP. LRA выбирается пользователем "
            "самостоятельно в обоих режимах (по умолчанию 20 LU).\n\n"
            "Ручной режим: LUFS и True Peak задаются пользователем.\n\n"
            "Частота дискретизации и битрейт берутся из оригинала.\n"
            "Выравнивание длительности по оригиналу является временной мерой для быстрого тестирования "
            "возможностей программы. Настоятельно рекомендуется выбрать файл соотвествущей оригинальному по длительности и темпу. \n\n"
            "Преобразование выполняется в два прохода. Сначала FFmpeg "
            "пытается применить линейную нормализацию; если заданные параметры "
            "не позволяют её выполнить, FFmpeg автоматически использует "
            "динамический режим. Фактически применённый режим записывается "
            "в отчёт. Измерения "
            "сохраняются в JSON в папке Reports. После преобразования каждый "
            "итоговый файл автоматически анализируется. Результаты появятся "
            "во вкладке «Итоговый отчёт»."
        ),

        "conversion_mode": "Режим преобразования",
        "automatic": "Автоматические настройки оригинала",
        "manual": "Ручные настройки громкости",
        "no_processing": "Обработка не требуется",
        "manual_lufs": "Целевой Integrated Loudness (LUFS)",
        "manual_peak": "Целевой True Peak (dBTP)",
        "target_lra": "Целевой диапазон громкости (LRA, LU)",
        "auto_value": "Авто",
        "align_duration": "Выровнять длительность по оригиналу",
        "conversion_folder": "Папка результата",
        "conversion_done": "Преобразование завершено.",
        "conversion_confirm": (
            "Будут преобразованы все сопоставленные файлы "
            "с успешно завершённым анализом.\n\nПродолжить?"
        ),
        "conversion_no_files": "Нет файлов, готовых к преобразованию.",
        "conversion_status": "Состояние преобразования",
        "mono": "Моно",
        "stereo": "Стерео",
        "not_applicable": "Не применимо",
        "all_files": "Все файлы",
        "duration_note": (
            "Длительность не изменяется во время анализа. "
            "Её выравнивание доступно только на этапе преобразования."
        ),
        "invalid_values": "Введите корректные числовые значения LUFS и True Peak.",
        "invalid_peak": "True Peak должен быть не выше 0 dBTP.",
        "automatic_missing": (
            "У некоторых оригиналов отсутствует измерение LUFS. "
            "Автоматическое преобразование этих файлов невозможно."
        ),
        "conversion_success": "Успешно",
        "conversion_failed": "Ошибок",
        "output_format": "Формат результата: .vba (OGG/Vorbis)",
        "final_original": "Анализ оригинала",
        "final_replacement": "Анализ замены",
        "final_output": "Анализ итогового файла",
        "final_original_title": "Анализ оригинала",
        "final_replacement_title": "Анализ замены — сравнение с оригиналом",
        "final_output_title": "Анализ итогового файла — сравнение с заменой",
        "final_output_title_auto": "Анализ итогового файла — сравнение с оригиналом",
        "warning_true_peak": (
            "Значение параметра True Peak слишком высокое! Это может привести "
            "к искажениям при воспроизведении и конвертации аудио."
        ),
        "warning_duration": (
            "Чтобы избежать ошибок игры, рекомендуется заменить файл на тот, "
            "который будет соответствовать оригиналу по длительности "
            "(и по темпу — для адаптивной музыки)."
        ),
        "warning_channels": (
            "ВНИМАНИЕ: у оригинала стерео, а у файла замены моно.\n"
            "Рекомендуется заменить этот файл на стереоверсию: в противном случае звук "
            "может некорректно воспроизводиться в игровом движке."
        ),
        "info_channels_mono": (
            "У оригинала моно, а файл замены стерео. При преобразовании файл будет "
            "автоматически преобразован в моно, заранее проверьте моносовместимость."
        ),
        "analyze_existing_prompt": (
            "Для этой категории уже есть результаты анализа.\n\n"
            "Да — проанализировать только новые или изменившиеся файлы.\n"
            "Нет — проанализировать все файлы заново и полностью перезаписать отчёт.\n"
            "Отмена — ничего не менять."
        ),
        "warning_lra": (
            "При таком расхождении показателя LRA относительно оригинала "
            "динамический диапазон аудио заметно отличается. Разница между самым"
            "тихим и самым громким звуками слишком велика (или низка). А значит может"
            "не соответсвовать балансу громкостей задуманному"
            "разработчиками игры."
        ),
        "warning_general": (
            "Параметр слишком сильно отличается от оригинала, это может повлиять "
            "на его громкостной баланс относительно других звуков игры."
        ),
        "file": "Файл",
        "final_report_ready": "Итоговый анализ готов.",
        "final_report_saved": "Отчёт итогового анализа сохранён:",
        "no_final_results": "Нет результатов для отображения.",
        "output_analysis_error": "Не удалось проанализировать итоговый файл.",
        "conversion_success_message": (
            "Преобразование завершено.\n"
            "Итоговые файлы проанализированы."
        ),
    },

    "en": {
        "project": "Project",
        "original_analysis": "Original Analysis",
        "matching": "Matching",
        "replacement_analysis": "Replacement Analysis",
        "conversion": "Conversion",
        "final_report": "Final Report",
        "settings": "Settings",
        "log": "Log",

        "language": "Interface language",
        "theme": "Appearance",
        "dark": "Dark",
        "light": "Light",

        "exported_folder": "Original resources folder",
        "replacement_folder": "User replacement folder",
        "ffmpeg": "FFmpeg",
        "ffprobe": "FFprobe",

        "browse": "Browse",
        "save_settings": "Save settings",
        "scan_originals": "Scan originals",
        "analyze_originals": "Analyze",
        "project_guide": "Workflow:\n1. Click “Scan originals” to find audio files in Exported_Resources.\n2. Open “Original Analysis” and click “Analyze”.\n3. In “Matching”, select the folder containing your replacement files.\n4. Review the replacement analysis and run conversion.\n5. Compare original, replacement and converted files in the final report.",
        "select_replacements": "Select replacement folder",
        "analyze_replacements": "Analyze replacements",
        "start_conversion": "Start conversion",
        "clear_log": "Clear log",

        "original_file": "Original file",
        "replacement_file": "User file",
        "status": "Status",
        "duration": "Duration",
        "lufs": "Integrated Loudness",
        "true_peak": "True Peak",
        "lra": "Loudness Range",
        "sample_rate": "Sample rate",
        "bit_depth": "Bit depth",
        "bitrate": "Bitrate",
        "channels": "Channels",
        "codec": "Codec",

        "not_scanned": "Not scanned",
        "scanning": "Scanning...",
        "analyzing": "Analyzing...",
        "ready": "Ready",
        "matched": "Matched",
        "unmatched": "Not found",
        "ambiguous": "Ambiguous match",
        "error": "Analysis error",
        "not_analyzed": "Not analyzed",
        "converted": "Converted",
        "conversion_error": "Conversion error",

        "matching_info": (
            "Place user audio files in one folder.\n"
            "Each filename must match the original resource it replaces. "
            "The extension may be different.\n\n"
            "Matching is performed by filename without extension. "
            "Manual file assignment is not available."
        ),

        "no_originals": "No audio files found in Exported_Resources.",
        "folder_missing": "Exported_Resources folder was not found.",
        "no_replacement_files": "No audio files found in the selected folder.",
        "scan_first": "Scan the original resources first.",
        "nothing_to_analyze": "There are no matched files to analyze.",
        "ffmpeg_missing": "FFmpeg could not be found.",
        "ffprobe_missing": "FFprobe could not be found.",
        "select_ffmpeg": "Select the FFmpeg executable.",
        "select_ffprobe": "Select the FFprobe executable.",
        "duplicate_warning": (
            "Duplicate filenames detected. These files cannot be matched "
            "unambiguously. Check the filenames."
        ),

        "scan_complete": "Original audio analysis completed.",
        "replacement_scan_complete": "Replacement audio analysis completed.",
        "report_saved": "Report saved:",
        "saved": "Settings saved.",
        "log_app_started": "Application started.",
        "log_version": "Version: {version}",
        "log_settings_error": "Settings save error: {error}",
        "log_settings_refresh_error": "Could not refresh shared settings: {error}",
        "log_replacements_found": "Replacement audio files found: {count}.",
        "log_missing_folder": "Folder not found: {path}",
        "log_original_scanned": "Original files scanned: {count}",
        "log_converted": "Converted and analyzed: {filename}",
        "log_conversion_failed": "Conversion failed: {filename}: {error}",
        "log_conversion_finished": "Conversion finished. Success: {success}; failed: {failed}",
        "log_worker_error": "Worker error: {error}",
        "log_matching_complete": "Automatic matching complete: {matched} / {total}",
        "log_start_replacement": "Starting replacement analysis: {count} files.",
        "original_count": "Original files",
        "matched_count": "Matched",
        "unmatched_count": "Not found",
        "close_confirm": "Close the application?",

        "conversion_info": (
            "The output will be a .vba file (OGG/Vorbis with a .vba extension).\n\n"
            "Automatic mode: LUFS is taken individually from each corresponding "
            "original. True Peak is set to -0.2 dBTP. LRA is selected by the user "
            "in both modes (default: 10 LU).\n\n"
            "Manual mode: LUFS and True Peak are specified by the user.\n"
            "Sample rate and bitrate are taken from the original.\n\n"
            "Duration alignment is a temporary measure for testing the program's capabilities.\n" 
            "It is recommended to select a file with an appropriate duration and tempo.\n\n"
            "Conversion uses two-pass loudnorm. FFmpeg attempts linear "
            "normalization first and automatically falls back to dynamic mode "
            "when the requested settings cannot be achieved linearly. The actual "
            "normalization type is recorded in the report. Measurements are saved "
            "as JSON in the "
            "Reports folder. Every output file is then analyzed automatically. "
            "Results will appear in the Final Report tab."
        ),

        "conversion_mode": "Conversion mode",
        "automatic": "Automatic original settings",
        "manual": "Manual loudness settings",
        "no_processing": "No processing required",
        "manual_lufs": "Target Integrated Loudness (LUFS)",
        "manual_peak": "Target True Peak (dBTP)",
        "target_lra": "Target Loudness Range (LRA, LU)",
        "auto_value": "Auto",
        "align_duration": "Align duration to original",
        "conversion_folder": "Output folder",
        "conversion_done": "Conversion completed.",
        "conversion_confirm": (
            "All matched files with successful analysis will be converted.\n\n"
            "Continue?"
        ),
        "conversion_no_files": "There are no files ready for conversion.",
        "conversion_status": "Conversion status",
        "mono": "Mono",
        "stereo": "Stereo",
        "not_applicable": "N/A",
        "all_files": "All files",
        "duration_note": (
            "Duration is not changed during analysis. Duration alignment "
            "is available only during conversion."
        ),
        "invalid_values": "Enter valid numeric LUFS and True Peak values.",
        "invalid_peak": "True Peak must be 0 dBTP or lower.",
        "automatic_missing": (
            "Some originals are missing LUFS measurements. "
            "Automatic conversion is unavailable for those files."
        ),
        "conversion_success": "Success",
        "conversion_failed": "Failed",
        "output_format": "Output format: .vba (OGG/Vorbis)",
        "final_original": "Original analysis",
        "final_replacement": "Replacement analysis",
        "final_output": "Final file analysis",
        "final_original_title": "Original analysis",
        "final_replacement_title": "Replacement analysis — comparison with original",
        "final_output_title": "Final file analysis — comparison with replacement",
        "final_output_title_auto": "Final file analysis — comparison with original",
        "warning_true_peak": (
            "The True Peak value is too high! This may cause distortion "
            "during audio playback and conversion."
        ),
        "warning_duration": (
            "To avoid in-game errors, it is recommended to replace the file "
            "with one that matches the original duration (and tempo for adaptive music)."
        ),
        "warning_channels": (
            "WARNING: the original is stereo, but the replacement is mono.\n"
            "Replace it with a stereo version; otherwise, audio may not play correctly "
            "in the game engine."
        ),
        "info_channels_mono": (
            "The original is mono and the replacement is stereo. During conversion, "
            "the replacement will automatically be converted to mono to match the original."
        ),
        "analyze_existing_prompt": (
            "Analysis results already exist for this category.\n\n"
            "Yes — analyze only new or changed files.\n"
            "No — analyze all files again and completely overwrite the report.\n"
            "Cancel — do nothing."
        ),
        "warning_lra": (
            "This difference in LRA compared with the original means the audio's "
            "dynamic range has changed noticeably. The contrast between quiet and "
            "loud sections may be perceived differently, which can disrupt the "
            "loudness balance between game sounds established by the developers."
        ),
        "warning_general": (
            "This parameter differs too much from the original, which may affect "
            "its loudness balance relative to other game sounds."
        ),
        "file": "File",
        "final_report_ready": "Final analysis completed.",
        "final_report_saved": "Final analysis report saved:",
        "no_final_results": "There are no results to display.",
        "output_analysis_error": "Could not analyze the final file.",
        "conversion_success_message": (
            "Conversion completed.\n"
            "Final files have been analyzed."
        ),
    }
}


# ============================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def format_duration(seconds):
    if seconds is None:
        return "—"

    try:
        seconds = float(seconds)

        if seconds < 0:
            return "—"

        minutes = int(seconds // 60)
        remaining = seconds - minutes * 60

        return f"{minutes:02d}:{remaining:06.3f}"

    except (TypeError, ValueError):
        return "—"


def format_number(value, suffix="", precision=2):
    if value is None:
        return "—"

    try:
        return f"{float(value):.{precision}f}{suffix}"
    except (TypeError, ValueError):
        return "—"


def parse_numeric(value):
    try:
        number = float(value)

        if number in (float("inf"), float("-inf")):
            return None

        if number != number:
            return None

        return number

    except (TypeError, ValueError):
        return None


def format_bitrate(value):
    if value is None:
        return "—"

    try:
        return f"{int(value) / 1000:.0f} kbps"
    except (TypeError, ValueError):
        return "—"


def find_json_block(text):
    if not text:
        return None

    decoder = json.JSONDecoder()

    for match in reversed(list(re.finditer(r"\{", text))):
        try:
            result, _ = decoder.raw_decode(text[match.start():])

            if isinstance(result, dict) and (
                "input_i" in result or "input_tp" in result
            ):
                return result

        except json.JSONDecodeError:
            continue

    return None


def detect_bit_depth(stream):
    for field in ("bits_per_raw_sample", "bits_per_sample"):
        try:
            value = int(stream.get(field))

            if value > 0:
                return value

        except (TypeError, ValueError):
            pass

    codec = str(stream.get("codec_name", "")).lower()
    match = re.search(r"pcm_[a-z]*?(\d+)", codec)

    if match:
        return int(match.group(1))

    return None


def detect_channel_layout(stream):
    try:
        channels = int(stream.get("channels"))
    except (TypeError, ValueError):
        channels = None

    if channels == 1:
        return "Mono"

    if channels == 2:
        return "Stereo"

    layout = stream.get("channel_layout")

    if layout:
        return str(layout)

    if channels:
        return f"{channels} channels"

    return None


def find_executable(name):
    found = shutil.which(name)

    if found:
        return found

    candidates = [
        BASE_DIR / name,
        BASE_DIR / f"{name}.exe",
        BASE_DIR / "ffmpeg" / f"{name}.exe",
        BASE_DIR / "ffmpeg" / name,
    ]

    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return str(candidate)

    return ""


def scan_audio_files(folder):
    folder = Path(folder)

    if not folder.exists():
        return []

    files = []

    for path in folder.rglob("*"):
        if not path.is_file():
            continue

        extension = path.suffix.lower()

        if (
            extension in AUDIO_EXTENSIONS
            and extension not in CONTAINER_EXTENSIONS
        ):
            files.append(path)

    return sorted(
        files,
        key=lambda p: (p.name.casefold(), str(p).casefold())
    )


def safe_filename(name):
    return re.sub(r'[<>:"/\\|?*]', "_", name)


def run_subprocess(cmd, timeout=900):
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        creationflags=(
            subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
    )


# ============================================================
# FFPROBE — ТЕХНИЧЕСКИЕ ХАРАКТЕРИСТИКИ
# ============================================================

def probe_audio(ffprobe_path, file_path):
    cmd = [
        ffprobe_path,
        "-v", "error",
        "-show_entries",
        (
            "format=duration,bit_rate:"
            "stream=index,codec_type,codec_name,duration,sample_rate,"
            "channels,channel_layout,bits_per_sample,"
            "bits_per_raw_sample,sample_fmt,bit_rate"
        ),
        "-of", "json",
        str(file_path)
    ]

    result = run_subprocess(cmd, timeout=180)

    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "FFprobe failed")

    data = json.loads(result.stdout)

    streams = [
        stream for stream in data.get("streams", [])
        if stream.get("codec_type") == "audio"
    ]

    if not streams:
        raise RuntimeError("No audio stream found")

    stream = streams[0]
    fmt = data.get("format", {})

    # Некоторые кодеки/контейнеры отдают неполный набор полей при show_entries.
    # Повторный запрос полного первого аудиопотока помогает получить параметры mono-файлов.
    if not stream.get("channels") or not stream.get("sample_rate"):
        fallback_cmd = [
            ffprobe_path, "-v", "error", "-select_streams", "a:0",
            "-show_streams", "-show_format", "-of", "json", str(file_path)
        ]
        fallback = run_subprocess(fallback_cmd, timeout=180)
        if fallback.returncode == 0:
            try:
                fallback_data = json.loads(fallback.stdout)
                fallback_streams = fallback_data.get("streams", [])
                if fallback_streams:
                    full_stream = fallback_streams[0]
                    for field in ("channels", "channel_layout", "sample_rate", "bits_per_sample",
                                  "bits_per_raw_sample", "sample_fmt", "bit_rate", "duration"):
                        if stream.get(field) in (None, "", "0") and full_stream.get(field) not in (None, "", "0"):
                            stream[field] = full_stream[field]
                    if not fmt:
                        fmt = fallback_data.get("format", {})
            except (ValueError, TypeError, IndexError):
                pass

    duration = parse_numeric(fmt.get("duration"))

    if duration is None:
        duration = parse_numeric(stream.get("duration"))

    try:
        sample_rate = int(stream.get("sample_rate"))
    except (TypeError, ValueError):
        sample_rate = None

    try:
        channels = int(stream.get("channels"))
    except (TypeError, ValueError):
        channels = None

    bit_depth = detect_bit_depth(stream)

    bitrate = parse_numeric(stream.get("bit_rate"))

    if bitrate is None:
        bitrate = parse_numeric(fmt.get("bit_rate"))

    codec = str(stream.get("codec_name", "")).lower()

    if bitrate is None and codec.startswith("pcm_"):
        if sample_rate and channels and bit_depth:
            bitrate = sample_rate * channels * bit_depth

    return {
        "duration": duration,
        "lufs": None,
        "true_peak": None,
        "lra": None,
        "sample_rate": sample_rate,
        "bit_depth": bit_depth,
        "bitrate": int(bitrate) if bitrate is not None else None,
        "channels": channels,
        "channel_layout": detect_channel_layout(stream),
        "codec": stream.get("codec_name"),
        "sample_format": stream.get("sample_fmt"),
    }


# ============================================================
# FFMPEG — LOUDNESS ANALYSIS
# ============================================================

def analyze_loudness(ffmpeg_path, file_path):
    cmd = [
        ffmpeg_path,
        "-hide_banner",
        "-nostats",
        "-i", str(file_path),
        "-af",
        "loudnorm=I=-24:TP=-1.0:LRA=7:print_format=json",
        "-f", "null",
        "-"
    ]

    result = run_subprocess(cmd, timeout=900)

    output = (result.stderr or "") + "\n" + (result.stdout or "")
    stats = find_json_block(output)

    if not stats:
        raise RuntimeError("Could not read loudness measurement")

    return {
        "lufs": parse_numeric(stats.get("input_i")),
        "true_peak": parse_numeric(stats.get("input_tp")),
        "lra": parse_numeric(stats.get("input_lra")),
    }


# ============================================================
# ПОЛНЫЙ АНАЛИЗ ФАЙЛА
# ============================================================

def analyze_audio(ffmpeg_path, ffprobe_path, file_path):
    record = {
        "duration": None,
        "lufs": None,
        "true_peak": None,
        "lra": None,
        "sample_rate": None,
        "bit_depth": None,
        "bitrate": None,
        "channels": None,
        "channel_layout": None,
        "codec": None,
        "sample_format": None,
        "error": None,
        "loudness_error": None,
    }

    try:
        record.update(probe_audio(ffprobe_path, file_path))

    except Exception as exc:
        record["error"] = str(exc)
        return record

    try:
        record.update(analyze_loudness(ffmpeg_path, file_path))

    except Exception as exc:
        record["loudness_error"] = str(exc)

    return record


# ============================================================
# ТЕКСТОВЫЕ ОТЧЁТЫ
# ============================================================

def analysis_record_to_text(filename, data):
    lines = [
        f"File: {filename}",
        f"Duration: {format_duration(data.get('duration'))}",
        f"Integrated Loudness: {format_number(data.get('lufs'), ' LUFS')}",
        f"True Peak: {format_number(data.get('true_peak'), ' dBTP')}",
        f"Loudness Range: {format_number(data.get('lra'), ' LU')}",
        f"Sample Rate: {data.get('sample_rate') or 'N/A'} Hz",
        (
            f"Bit Depth: {data.get('bit_depth')} bit"
            if data.get("bit_depth") else "Bit Depth: N/A"
        ),
        f"Bitrate: {format_bitrate(data.get('bitrate'))}",
        f"Channels: {data.get('channel_layout') or 'N/A'}",
        f"Codec: {data.get('codec') or 'N/A'}",
    ]

    if data.get("error"):
        lines.append(f"Analysis error: {data['error']}")

    if data.get("loudness_error"):
        lines.append(f"Loudness analysis error: {data['loudness_error']}")

    return "\n".join(lines)


def save_analysis_report(path, title, records):
    lines = [
        APP_NAME,
        title,
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 76,
        "",
    ]

    for record in records:
        lines.append(
            analysis_record_to_text(
                record["name"],
                record.get("analysis", {})
            )
        )
        lines.extend(["", "-" * 76, ""])

    path.write_text("\n".join(lines), encoding="utf-8")


def save_comparison_report(path, records):
    lines = [
        APP_NAME,
        "AUDIO COMPARISON REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 76,
        "",
    ]

    comparisons = [
        ("duration", "Duration"),
        ("lufs", "Integrated Loudness"),
        ("true_peak", "True Peak"),
        ("lra", "Loudness Range"),
        ("sample_rate", "Sample Rate"),
        ("bit_depth", "Bit Depth"),
        ("bitrate", "Bitrate"),
        ("channels", "Channels"),
    ]

    for record in records:
        original = record.get("analysis", {})
        replacement = record.get("replacement_analysis", {})

        lines.extend([
            f"ORIGINAL: {record['name']}",
            f"REPLACEMENT: {record.get('replacement_name') or 'N/A'}",
            f"STATUS: {record.get('status', 'N/A')}",
            "",
            "PARAMETER COMPARISON:",
        ])

        for key, label in comparisons:
            ov = original.get(key)
            rv = replacement.get(key)

            if key == "duration":
                ov = format_duration(ov)
                rv = format_duration(rv)

            elif key == "lufs":
                ov = format_number(ov, " LUFS")
                rv = format_number(rv, " LUFS")

            elif key == "true_peak":
                ov = format_number(ov, " dBTP")
                rv = format_number(rv, " dBTP")

            elif key == "lra":
                ov = format_number(ov, " LU")
                rv = format_number(rv, " LU")

            elif key == "sample_rate":
                ov = f"{ov} Hz" if ov else "N/A"
                rv = f"{rv} Hz" if rv else "N/A"

            elif key == "bit_depth":
                ov = f"{ov} bit" if ov else "N/A"
                rv = f"{rv} bit" if rv else "N/A"

            elif key == "bitrate":
                ov = format_bitrate(ov)
                rv = format_bitrate(rv)

            elif key == "channels":
                ov = original.get("channel_layout") or "N/A"
                rv = replacement.get("channel_layout") or "N/A"

            lines.append(
                f"{label}: Original = {ov}; Replacement = {rv}"
            )

        od = original.get("duration")
        rd = replacement.get("duration")

        if od is not None and rd is not None:
            lines.append(f"Duration difference: {rd - od:+.3f} sec")

        lines.extend([
            "",
            "ORIGINAL DETAILS:",
            analysis_record_to_text(record["name"], original),
            "",
            "REPLACEMENT DETAILS:",
            analysis_record_to_text(
                record.get("replacement_name") or "N/A",
                replacement
            ),
            "",
            "-" * 76,
            "",
        ])

    path.write_text("\n".join(lines), encoding="utf-8")


def comparison_percent(original, compared, metric):
    try:
        old, new = float(original), float(compared)
        if old == 0:
            return None
        if metric == "lufs":
            return (10 ** ((new - old) / 10.0) - 1.0) * 100.0
        if metric == "true_peak":
            return (10 ** ((new - old) / 20.0) - 1.0) * 100.0
        return ((new - old) / abs(old)) * 100.0
    except (TypeError, ValueError, OverflowError):
        return None


def save_final_report(path, records):
    lines = [
        APP_NAME,
        "FINAL AUDIO ANALYSIS REPORT",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 90,
        "",
        "This report compares original, replacement and converted audio files.",
        "",
    ]

    for record in records:
        if record.get("conversion_status") != "converted":
            continue

        lines.extend([
            "=" * 90,
            f"ORIGINAL FILE: {record['name']}",
            f"REPLACEMENT FILE: {record.get('replacement_name') or 'N/A'}",
            f"FINAL FILE: {Path(record['converted_path']).name}",
            "",
            "[ORIGINAL ANALYSIS]",
            analysis_record_to_text(
                record["name"],
                record.get("analysis", {})
            ),
            "",
            "[REPLACEMENT ANALYSIS]",
            analysis_record_to_text(
                record.get("replacement_name") or "N/A",
                record.get("replacement_analysis", {})
            ),
            "",
            "[FINAL FILE ANALYSIS]",
            analysis_record_to_text(
                Path(record["converted_path"]).name,
                record.get("converted_analysis", {})
            ),
            "",
        ])

        original_duration = record.get("analysis", {}).get("duration")
        final_duration = record.get("converted_analysis", {}).get("duration")

        if original_duration is not None and final_duration is not None:
            lines.append(
                f"Final duration difference from original: "
                f"{final_duration - original_duration:+.3f} sec"
            )

        original_lufs = record.get("analysis", {}).get("lufs")
        final_lufs = record.get("converted_analysis", {}).get("lufs")

        if original_lufs is not None and final_lufs is not None:
            lines.append(
                f"Final LUFS difference from original: "
                f"{final_lufs - original_lufs:+.2f} LU"
            )

        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


# ============================================================
# КОНВЕРТАЦИЯ В VBA (OGG/VORBIS)
# ============================================================

def convert_audio_file(
    ffmpeg_path, source_path, output_path, original_analysis,
    target_lufs, target_peak, target_lra, align_duration,
    replacement_duration=None
):
    """Two-pass EBU R128 normalization; allow FFmpeg dynamic fallback."""
    sample_rate = original_analysis.get("sample_rate")
    bitrate = original_analysis.get("bitrate")
    target_channels = original_analysis.get("channels")
    original_duration = original_analysis.get("duration")
    if target_lufs is None or target_peak is None:
        raise RuntimeError("LUFS or True Peak target is unavailable")

    measure_cmd = [
        ffmpeg_path, "-hide_banner", "-nostats", "-i", str(source_path),
        "-af", f"loudnorm=I={target_lufs}:TP={target_peak}:LRA={target_lra}:print_format=json",
        "-f", "null", "-"
    ]
    measured = run_subprocess(measure_cmd, timeout=3600)
    stats = find_json_block((measured.stderr or "") + "\n" + (measured.stdout or ""))
    if measured.returncode != 0 or not stats:
        raise RuntimeError((measured.stderr or "Could not measure loudness in pass 1")[-2500:])

    required = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    if any(stats.get(key) in (None, "-inf", "inf", "nan") for key in required):
        raise RuntimeError("First-pass loudness measurements are incomplete")

    loudnorm = (
        f"loudnorm=I={target_lufs}:TP={target_peak}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=json"
    )
    filters = [loudnorm]
    # Выравниваем только при расхождении строго более 0,1 секунды.
    if (align_duration and original_duration is not None
            and replacement_duration is not None
            and abs(replacement_duration - original_duration) > 0.1):
        filters.extend(["apad", f"atrim=duration={original_duration:.6f}", "asetpts=PTS-STARTPTS"])

    cmd = [ffmpeg_path, "-hide_banner", "-y", "-i", str(source_path), "-vn", "-af", ",".join(filters), "-c:a", "libvorbis"]
    # Сохраняем количество каналов оригинала: моно остаётся моно, стерео — стерео.
    if target_channels in (1, 2):
        cmd.extend(["-ac", str(target_channels)])
    if sample_rate:
        cmd.extend(["-ar", str(sample_rate)])
    if bitrate and bitrate > 0:
        cmd.extend(["-b:a", str(int(bitrate))])
    cmd.extend(["-f", "ogg"])
    if (align_duration and original_duration is not None
            and replacement_duration is not None
            and abs(replacement_duration - original_duration) > 0.1):
        cmd.extend(["-t", f"{original_duration:.6f}"])
    cmd.append(str(output_path))
    result = run_subprocess(cmd, timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[-2500:] or "FFmpeg conversion failed")
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Output file was not created")

    # Keep the output even if FFmpeg falls back to dynamic normalization.
    # Record the actual mode so it remains visible for quality review.
    second_pass_stats = find_json_block(
        (result.stderr or "") + "\n" + (result.stdout or "")
    )
    normalization_type = str(
        (second_pass_stats or {}).get("normalization_type", "unknown")
    ).strip().lower() or "unknown"

    stats["second_pass_normalization_type"] = normalization_type
    stats["second_pass_output_i"] = (second_pass_stats or {}).get("output_i")
    stats["second_pass_output_tp"] = (second_pass_stats or {}).get("output_tp")
    stats["target_lra"] = target_lra
    return stats


def convert_audio_file_without_processing(
    ffmpeg_path, source_path, output_path, original_analysis,
    align_duration=False, ffprobe_path=None
):
    """Конвертирует замену в OGG/Vorbis без нормализации громкости."""
    sample_rate = original_analysis.get("sample_rate")
    bitrate = original_analysis.get("bitrate")
    target_channels = original_analysis.get("channels")
    original_duration = original_analysis.get("duration")

    replacement_duration = None
    if ffprobe_path:
        try:
            replacement_duration = probe_audio(ffprobe_path, source_path).get("duration")
        except Exception:
            replacement_duration = None

    align = (
        bool(align_duration)
        and original_duration is not None
        and replacement_duration is not None
        and abs(replacement_duration - original_duration) > 0.1
    )

    cmd = [ffmpeg_path, "-hide_banner", "-y", "-i", str(source_path), "-vn", "-c:a", "libvorbis"]
    # Сохраняем количество каналов оригинала и без нормализации громкости.
    if target_channels in (1, 2):
        cmd.extend(["-ac", str(target_channels)])
    if sample_rate:
        cmd.extend(["-ar", str(sample_rate)])
    if bitrate and bitrate > 0:
        cmd.extend(["-b:a", str(int(bitrate))])
    if align:
        cmd.extend(["-af", f"apad,atrim=duration={original_duration:.6f},asetpts=PTS-STARTPTS", "-t", f"{original_duration:.6f}"])
    cmd.extend(["-f", "ogg", str(output_path)])

    result = run_subprocess(cmd, timeout=3600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip()[-2500:] or "FFmpeg Vorbis conversion failed")
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Output file was not created")

    return {
        "processing": "none",
        "duration_alignment_applied": align,
        "original_duration": original_duration,
        "replacement_duration": replacement_duration,
        "target_sample_rate": sample_rate,
        "target_bitrate": bitrate,
    }


# ============================================================
# ГЛАВНЫЙ КЛАСС

# ============================================================
# ПЕРСИСТЕНТНЫЙ КЭШ АНАЛИЗА
# ============================================================

def file_fingerprint(file_path):
    try:
        path = Path(file_path)
        stat = path.stat()
        return {"mtime_ns": stat.st_mtime_ns, "size": stat.st_size}
    except OSError:
        return None


def load_analysis_cache():
    try:
        if ANALYSIS_CACHE_JSON.exists():
            data = json.loads(ANALYSIS_CACHE_JSON.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {"original": {}, "replacement": {}}


def save_analysis_cache(cache):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    temp = ANALYSIS_CACHE_JSON.with_suffix(".tmp")
    temp.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(ANALYSIS_CACHE_JSON)


def analysis_is_complete(analysis):
    """Return True only when the file's basic probe analysis is usable.

    Loudness can legitimately be unavailable for some very short or damaged
    files, so it is not used as the sole completion marker. Core stream fields
    must exist; a legacy/cache record containing only a codec is incomplete.
    """
    if not isinstance(analysis, dict) or analysis.get("error"):
        return False

    required = ("duration", "sample_rate", "channels", "codec")
    for key in required:
        value = analysis.get(key)
        if value in (None, "", 0, "0"):
            return False

    try:
        if float(analysis["duration"]) <= 0:
            return False
        if int(analysis["sample_rate"]) <= 0:
            return False
        if int(analysis["channels"]) not in (1, 2):
            return False
    except (TypeError, ValueError):
        return False

    return True


def legacy_report_records(report_path):
    """Read records from older TXT reports, keyed by filename (legacy fallback)."""
    result = {}
    if not report_path.exists():
        return result
    try:
        content = report_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return result
    blocks = re.split(r"\n-{10,}\n", content)
    for block in blocks:
        name_match = re.search(r"(?m)^File:\s*(.+?)\s*$", block)
        if not name_match:
            continue
        name = name_match.group(1).strip()
        def number(pattern):
            m = re.search(pattern, block, re.I | re.M)
            if not m:
                return None
            return parse_numeric(m.group(1))
        channels = None
        ch_match = re.search(r"(?m)^Channels:\s*(.+?)\s*$", block)
        if ch_match:
            label = ch_match.group(1).strip().lower()
            channels = 1 if label in ("mono", "моно") else 2 if label in ("stereo", "стерео") else None
        duration_match = re.search(r"(?m)^Duration:\s*([0-9]+):([0-9.]+)", block)
        duration_value = (int(duration_match.group(1)) * 60 + float(duration_match.group(2))) if duration_match else number(r"^Duration:\s*([0-9.]+)")
        result[name.casefold()] = {
            "duration": duration_value,
            "lufs": number(r"^Integrated Loudness:\s*([-+0-9.]+)"),
            "true_peak": number(r"^True Peak:\s*([-+0-9.]+)"),
            "lra": number(r"^Loudness Range:\s*([-+0-9.]+)"),
            "sample_rate": number(r"^Sample Rate:\s*([0-9.]+)"),
            "bit_depth": number(r"^Bit Depth:\s*([0-9.]+)"),
            "bitrate": number(r"^Bitrate:\s*([0-9.]+)"),
            "channels": channels,
            "channel_layout": ("Mono" if channels == 1 else "Stereo" if channels == 2 else None),
            "codec": (re.search(r"(?m)^Codec:\s*(.+?)\s*$", block).group(1).strip()
                      if re.search(r"(?m)^Codec:\s*(.+?)\s*$", block) else None),
            "sample_format": None, "error": None, "loudness_error": None,
        }
    return result

# ============================================================

class MExMTFCCT:

    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION} — {APP_AUTHOR}")
        self.root.geometry("1600x950")
        self.root.minsize(1150, 720)

        self.events = queue.Queue()
        self.worker_running = False

        self.language = "en"
        self.theme = "light"

        self.ffmpeg_path = find_executable("ffmpeg")
        self.ffprobe_path = find_executable("ffprobe")

        self.replacement_folder = ""

        self.original_records = []
        self.replacement_files = []
        self.analysis_cache = load_analysis_cache()
        self._legacy_original_cache = legacy_report_records(ORIGINAL_REPORT)
        self._legacy_replacement_cache = legacy_report_records(REPLACEMENT_REPORT)
        self.original_analysis_completed = False
        self.replacement_analysis_completed = False
        self.conversion_completed = False
        self.last_conversion_counts = (0, 0)

        self.load_settings()

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.create_variables()
        self.create_interface()
        self.apply_theme()
        self.refresh_translations()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(100, self.process_queue)

        self.log(self.tr("log_app_started"))
        self.log(self.tr("log_version").format(version=APP_VERSION))

    # ========================================================
    # ПЕРЕВОДЫ
    # ========================================================

    def tr(self, key):
        return LANGUAGES[self.language].get(key, key)

    def toggle_language(self, value=None):
        self.language = value or (
            "en" if self.language == "ru" else "ru"
        )

        self.refresh_translations()
        self.save_settings()

    # ========================================================
    # НАСТРОЙКИ
    # ========================================================

    def load_settings(self):
        self.shared_settings = {}
        if not SETTINGS_FILE.exists():
            return

        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return
            self.shared_settings = data
            self.language = data.get("language", self.language)
            self.theme = data.get("theme", self.theme)
            self.ffmpeg_path = data.get("ffmpeg_path", self.ffmpeg_path)
            self.ffprobe_path = data.get("ffprobe_path", self.ffprobe_path)
            self.replacement_folder = data.get("replacement_folder", "")

            if self.language not in LANGUAGES:
                self.language = "en"
            if self.theme not in ("dark", "light"):
                self.theme = "light"
        except Exception as exc:
            self.shared_settings = {}
            # Повреждённый файл не должен останавливать запуск программы.
            print(f"Could not read shared settings: {exc}")

    def save_settings(self):
        # Не затираем остальные параметры основного приложения.
        data = dict(getattr(self, "shared_settings", {}) or {})
        try:
            if SETTINGS_FILE.exists():
                latest = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(latest, dict):
                    data.update(latest)
        except Exception:
            pass
        data.update({
            "language": self.language,
            "theme": self.theme,
            "ffmpeg_path": self.ffmpeg_path,
            "ffprobe_path": self.ffprobe_path,
            "replacement_folder": self.replacement_folder,
        })

        try:
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            temporary = SETTINGS_FILE.with_suffix(".tmp")
            temporary.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )
            os.replace(temporary, SETTINGS_FILE)
            self.shared_settings = data
            self.log(self.tr("saved"))
        except Exception as exc:
            self.log(self.tr("log_settings_error").format(error=exc))

    # ========================================================
    # ПЕРЕМЕННЫЕ
    # ========================================================

    def create_variables(self):
        self.language_var = tk.StringVar(value=self.language)
        self.theme_var = tk.StringVar(value=self.theme)

        self.ffmpeg_var = tk.StringVar(value=self.ffmpeg_path)
        self.ffprobe_var = tk.StringVar(value=self.ffprobe_path)

        self.exported_var = tk.StringVar(value=str(EXPORTED_DIR))

        self.original_status_var = tk.StringVar(value=self.tr("not_scanned"))
        self.match_status_var = tk.StringVar(value=self.tr("not_scanned"))
        self.replacement_status_var = tk.StringVar(value=self.tr("not_scanned"))

        self.conversion_mode_var = tk.StringVar(value="manual")

        self.manual_lufs_var = tk.StringVar(value="-14")
        self.manual_peak_var = tk.StringVar(value="-0.2")
        self.target_lra_var = tk.StringVar(value="20")

        self.auto_lufs_display_var = tk.StringVar(value=self.tr("auto_value"))
        self.auto_peak_display_var = tk.StringVar(value="-0.2")

        self.align_duration_var = tk.BooleanVar(value=False)
        self.conversion_status_var = tk.StringVar(value="")

    # ========================================================
    # ИНТЕРФЕЙС
    # ========================================================

    def create_interface(self):
        self.main_frame = ttk.Frame(self.root, padding=8)
        self.main_frame.pack(fill="both", expand=True)

        header = ttk.Frame(self.main_frame)
        header.pack(fill="x", pady=(0, 8))

        self.title_label = ttk.Label(
            header,
            text=f"{APP_NAME} v{APP_VERSION}",
            font=("Segoe UI", 16, "bold")
        )
        self.title_label.pack(side="left")

        self.author_label = ttk.Label(header, text=APP_AUTHOR)
        self.author_label.pack(side="right")

        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill="both", expand=True)

        self.project_tab = ttk.Frame(self.notebook, padding=10)
        self.original_tab = ttk.Frame(self.notebook, padding=10)
        self.matching_tab = ttk.Frame(self.notebook, padding=10)
        self.replacement_tab = ttk.Frame(self.notebook, padding=10)
        self.conversion_tab = ttk.Frame(self.notebook, padding=10)
        self.final_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.project_tab, text="Project")
        self.notebook.add(self.original_tab, text="Original Analysis")
        self.notebook.add(self.matching_tab, text="Matching")
        self.notebook.add(self.replacement_tab, text="Replacement Analysis")
        self.notebook.add(self.conversion_tab, text="Conversion")
        self.notebook.add(self.final_tab, text="Final Report")

        self.create_project_tab()
        self.create_settings_tab()
        self.create_original_tab()
        self.create_matching_tab()
        self.create_replacement_tab()
        self.create_conversion_tab()
        self.create_final_tab()
        self.create_log_panel()

    def create_section_label(self, parent, text):
        label = ttk.Label(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold")
        )
        label.pack(anchor="w", pady=(10, 5))
        return label

    def create_labeled_path(self, parent, label_key, variable, command):
        frame = ttk.Frame(parent)
        frame.pack(fill="x", pady=4)

        label = ttk.Label(frame, text=self.tr(label_key), width=25)
        label.pack(side="left")

        entry = ttk.Entry(frame, textvariable=variable)
        entry.pack(side="left", fill="x", expand=True, padx=5)

        button = ttk.Button(
            frame,
            text=self.tr("browse"),
            command=command
        )
        button.pack(side="right")

        return frame, label, entry, button

    # ========================================================
    # ПРОЕКТ
    # ========================================================

    def create_project_tab(self):
        self.project_title = self.create_section_label(
            self.project_tab,
            self.tr("project")
        )
        self.project_info = ttk.Label(
            self.project_tab,
            text=self.tr("project_guide"),
            justify="left",
            wraplength=1100
        )
        self.project_info.pack(anchor="w", fill="x", pady=(12, 18))
        self.project_scan_button = ttk.Button(
            self.project_tab,
            text=self.tr("scan_originals"),
            command=self.start_original_scan
        )
        self.project_scan_button.pack(anchor="w", pady=8)

    # ========================================================
    # ТАБЛИЦЫ АНАЛИЗА
    # ========================================================

    def create_analysis_tree(self, parent, columns, headers, widths):
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True)

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        compact_headings = {
            "name": ("Файл", "File"),
            "duration": ("Длительность", "Duration"),
            "lufs": ("LUFS", "LUFS"),
            "peak": ("True Peak", "True Peak"),
            "lra": ("LRA (LU)", "LRA (LU)"),
            "rate": ("Частота дискретизации", "Sample rate"),
            "depth": ("Битность", "Bit depth"),
            "bitrate": ("Битрейт", "Bitrate"),
            "channels": ("Каналы", "Channels"),
            "codec": ("Кодек", "Codec"),
        }
        minimum_widths = {
            "name": 150, "duration": 82, "lufs": 82, "peak": 82,
            "lra": 75, "rate": 95, "depth": 55, "bitrate": 75,
            "channels": 55, "codec": 60,
        }

        for column in columns:
            if column in compact_headings:
                heading = compact_headings[column][0 if self.language == "ru" else 1]
            else:
                heading = self.tr(headers[column])
            tree.heading(column, text=heading)
            tree.column(
                column,
                width=widths.get(column, 100),
                minwidth=minimum_widths.get(column, 65),
                stretch=True
            )

        scroll_y = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview
        )

        scroll_x = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        container.rowconfigure(0, weight=1)
        container.columnconfigure(0, weight=1)

        return tree

    def analysis_columns(self):
        return (
            "name", "duration", "lufs", "peak", "lra",
            "rate", "depth", "bitrate", "channels", "codec"
        )

    def analysis_headers(self):
        return {
            "name": "original_file",
            "duration": "duration",
            "lufs": "lufs",
            "peak": "true_peak",
            "lra": "lra",
            "rate": "sample_rate",
            "depth": "bit_depth",
            "bitrate": "bitrate",
            "channels": "channels",
            "codec": "codec",
        }

    def analysis_widths(self):
        # Компактные технические столбцы оставляют больше места
        # для имени файла и параметров, которые важнее при сравнении.
        return {
            "name": 250,
            "duration": 105,
            "lufs": 105,
            "peak": 100,
            "lra": 85,
            "rate": 115,
            "depth": 65,
            "bitrate": 90,
            "channels": 65,
            "codec": 70,
        }

    # ========================================================
    # АНАЛИЗ ОРИГИНАЛОВ
    # ========================================================

    def create_original_tab(self):
        top = ttk.Frame(self.original_tab)
        top.pack(fill="x", pady=(0, 8))

        self.original_analyze_button = ttk.Button(
            top,
            text=self.tr("analyze_originals"),
            command=self.start_original_analysis,
            state="disabled"
        )
        self.original_analyze_button.pack(side="left")

        self.original_status_label = ttk.Label(
            top,
            textvariable=self.original_status_var
        )
        self.original_status_label.pack(side="right")

        self.original_tree = self.create_analysis_tree(
            self.original_tab,
            self.analysis_columns(),
            self.analysis_headers(),
            self.analysis_widths()
        )

    # ========================================================
    # СОПОСТАВЛЕНИЕ
    # ========================================================

    def create_matching_tab(self):
        self.matching_info_label = ttk.Label(
            self.matching_tab,
            text=self.tr("matching_info"),
            justify="left"
        )
        self.matching_info_label.pack(
            anchor="w",
            fill="x",
            pady=(0, 10)
        )

        controls = ttk.Frame(self.matching_tab)
        controls.pack(fill="x", pady=5)

        self.replacement_folder_button = ttk.Button(
            controls,
            text=self.tr("select_replacements"),
            command=self.select_replacement_folder,
            state="disabled"
        )
        self.replacement_folder_button.pack(side="left")

        self.match_status_label = ttk.Label(
            controls,
            textvariable=self.match_status_var
        )
        self.match_status_label.pack(side="right")

        columns = ("original", "replacement", "status")

        self.match_tree = ttk.Treeview(
            self.matching_tab,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        for column, key in [
            ("original", "original_file"),
            ("replacement", "replacement_file"),
            ("status", "status")
        ]:
            self.match_tree.heading(column, text=self.tr(key))

        self.match_tree.column("original", width=360)
        self.match_tree.column("replacement", width=360)
        self.match_tree.column("status", width=190)

        scroll = ttk.Scrollbar(
            self.matching_tab,
            orient="vertical",
            command=self.match_tree.yview
        )

        self.match_tree.configure(yscrollcommand=scroll.set)

        self.match_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scroll.pack(side="right", fill="y")

    # ========================================================
    # АНАЛИЗ ЗАМЕН
    # ========================================================

    def create_replacement_tab(self):
        top = ttk.Frame(self.replacement_tab)
        top.pack(fill="x", pady=(0, 8))

        self.analyze_replacements_button = ttk.Button(
            top,
            text=self.tr("analyze_replacements"),
            command=self.start_replacement_analysis,
            state="disabled"
        )
        self.analyze_replacements_button.pack(side="left")

        self.replacement_status_label = ttk.Label(
            top,
            textvariable=self.replacement_status_var
        )
        self.replacement_status_label.pack(side="right")

        self.replacement_tree = self.create_analysis_tree(
            self.replacement_tab,
            self.analysis_columns(),
            self.analysis_headers(),
            self.analysis_widths()
        )
        self.replacement_tree.bind("<Motion>", self.on_replacement_tree_motion)
        self.replacement_tree.bind("<Leave>", self.hide_warning_tooltip)

    def on_replacement_tree_motion(self, event):
        row = self.replacement_tree.identify_row(event.y)
        column = self.replacement_tree.identify_column(event.x)
        column_kinds = {"#2": "duration", "#3": "lufs", "#4": "true_peak", "#5": "lra"}
        kind = column_kinds.get(column)
        if row and kind:
            values = self.replacement_tree.item(row, "values")
            index = {"duration": 1, "lufs": 2, "true_peak": 3, "lra": 4}[kind]
            if len(values) > index and "✉" in str(values[index]):
                self.show_warning_tooltip(event, self.warning_text(kind))
                return
        self.hide_warning_tooltip()

    # ========================================================
    # ПРЕОБРАЗОВАНИЕ
    # ========================================================

    def create_conversion_tab(self):
        self.conversion_info = ttk.Label(
            self.conversion_tab,
            text=self.tr("conversion_info"),
            justify="left",
            wraplength=1250
        )
        self.conversion_info.pack(
            anchor="w",
            fill="x",
            pady=(0, 12)
        )

        self.output_format_label = ttk.Label(
            self.conversion_tab,
            text=self.tr("output_format"),
            font=("Segoe UI", 10, "bold")
        )
        self.output_format_label.pack(anchor="w", pady=5)

        self.conversion_mode_label = ttk.Label(
            self.conversion_tab,
            text=self.tr("conversion_mode"),
            font=("Segoe UI", 11, "bold")
        )
        self.conversion_mode_label.pack(anchor="w", pady=(10, 5))

        self.auto_radio = ttk.Radiobutton(
            self.conversion_tab,
            text=self.tr("automatic"),
            variable=self.conversion_mode_var,
            value="automatic",
            command=self.update_conversion_controls
        )
        self.auto_radio.pack(anchor="w", pady=3)

        self.manual_radio = ttk.Radiobutton(
            self.conversion_tab,
            text=self.tr("manual"),
            variable=self.conversion_mode_var,
            value="manual",
            command=self.update_conversion_controls
        )
        self.manual_radio.pack(anchor="w", pady=3)

        self.no_processing_radio = ttk.Radiobutton(
            self.conversion_tab,
            text=self.tr("no_processing"),
            variable=self.conversion_mode_var,
            value="none",
            command=self.update_conversion_controls
        )
        self.no_processing_radio.pack(anchor="w", pady=3)

        settings_frame = ttk.Frame(self.conversion_tab)
        settings_frame.pack(fill="x", pady=8)

        self.manual_lufs_label = ttk.Label(
            settings_frame,
            text=self.tr("manual_lufs"),
            width=38
        )
        self.manual_lufs_label.grid(
            row=0, column=0, sticky="w", pady=5
        )

        self.manual_lufs_entry = ttk.Entry(
            settings_frame,
            textvariable=self.manual_lufs_var,
            width=15
        )
        self.manual_lufs_entry.grid(
            row=0, column=1, sticky="w", pady=5
        )

        self.manual_peak_label = ttk.Label(
            settings_frame,
            text=self.tr("manual_peak"),
            width=38
        )
        self.manual_peak_label.grid(
            row=1, column=0, sticky="w", pady=5
        )

        self.manual_peak_entry = ttk.Entry(
            settings_frame,
            textvariable=self.manual_peak_var,
            width=15
        )
        self.manual_peak_entry.grid(
            row=1, column=1, sticky="w", pady=5
        )

        self.target_lra_label = ttk.Label(
            settings_frame,
            text=self.tr("target_lra"),
            width=38
        )
        self.target_lra_label.grid(
            row=2, column=0, sticky="w", pady=5
        )

        self.target_lra_spinbox = ttk.Spinbox(
            settings_frame,
            textvariable=self.target_lra_var,
            from_=1,
            to=50,
            increment=1,
            width=13
        )
        self.target_lra_spinbox.grid(
            row=2, column=1, sticky="w", pady=5
        )

        self.align_duration_check = ttk.Checkbutton(
            self.conversion_tab,
            text=self.tr("align_duration"),
            variable=self.align_duration_var
        )
        self.align_duration_check.pack(anchor="w", pady=10)

        self.conversion_button = ttk.Button(
            self.conversion_tab,
            text=self.tr("start_conversion"),
            command=self.start_conversion
        )
        self.conversion_button.pack(anchor="w", pady=10)

        self.conversion_status_label = ttk.Label(
            self.conversion_tab,
            textvariable=self.conversion_status_var
        )
        self.conversion_status_label.pack(anchor="w", pady=5)

        self.update_conversion_controls()

    def update_conversion_controls(self):
        mode = self.conversion_mode_var.get()
        if mode == "manual":
            self.manual_lufs_entry.configure(state="normal", textvariable=self.manual_lufs_var)
            self.manual_peak_entry.configure(state="normal", textvariable=self.manual_peak_var)
            self.target_lra_spinbox.configure(state="normal")
        elif mode == "automatic":
            self.manual_lufs_entry.configure(state="readonly", textvariable=self.auto_lufs_display_var)
            self.manual_peak_entry.configure(state="readonly", textvariable=self.auto_peak_display_var)
            self.target_lra_spinbox.configure(state="normal")
        else:
            self.manual_lufs_entry.configure(state="disabled", textvariable=self.manual_lufs_var)
            self.manual_peak_entry.configure(state="disabled", textvariable=self.manual_peak_var)
            self.target_lra_spinbox.configure(state="disabled")

    # ========================================================
    # ИТОГОВЫЙ ОТЧЁТ
    # ========================================================

    def create_final_tab(self):
        self.final_info_label = ttk.Label(
            self.final_tab,
            text=self.tr("no_final_results"),
            justify="left"
        )
        self.final_info_label.pack(anchor="w", fill="x", pady=(0, 8))

        selector = ttk.Frame(self.final_tab)
        selector.pack(fill="x", pady=(0, 8))
        self.final_view_buttons = {}
        for key in ("original", "replacement", "output"):
            button = ttk.Button(
                selector,
                text=self.tr({"original": "final_original", "replacement": "final_replacement", "output": "final_output"}[key]),
                command=lambda selected=key: self.show_final_view(selected)
            )
            button.pack(side="left", padx=(0, 6))
            self.final_view_buttons[key] = button

        self.final_tree = self.create_analysis_tree(
            self.final_tab, self.analysis_columns(),
            self.analysis_headers(), self.analysis_widths()
        )
        self.final_text_frame = ttk.Frame(self.final_tab)
        self.final_text = tk.Text(
            self.final_text_frame, wrap="none", height=24,
            font=("Consolas", 10), state="disabled"
        )
        final_scroll_y = ttk.Scrollbar(self.final_text_frame, orient="vertical", command=self.final_text.yview)
        final_scroll_x = ttk.Scrollbar(self.final_text_frame, orient="horizontal", command=self.final_text.xview)
        self.final_text.configure(yscrollcommand=final_scroll_y.set, xscrollcommand=final_scroll_x.set)
        self.final_text.grid(row=0, column=0, sticky="nsew")
        final_scroll_y.grid(row=0, column=1, sticky="ns")
        final_scroll_x.grid(row=1, column=0, sticky="ew")
        self.final_text_frame.rowconfigure(0, weight=1)
        self.final_text_frame.columnconfigure(0, weight=1)
        self.final_view = "original"

    def refresh_final_table(self):
        self.show_final_view(self.final_view, update_status=True)

    @staticmethod
    def comparison_percent(original, compared, metric):
        try:
            old = float(original)
            new = float(compared)
            if old == 0:
                return None
            if metric in ("lufs",):
                return (10 ** ((new - old) / 10.0) - 1.0) * 100.0
            if metric in ("true_peak",):
                return (10 ** ((new - old) / 20.0) - 1.0) * 100.0
            return ((new - old) / abs(old)) * 100.0
        except (TypeError, ValueError, OverflowError):
            return None

    def warning_text(self, kind):
        key = {
            "true_peak": "warning_true_peak",
            "duration": "warning_duration",
            "lra": "warning_lra",
        }.get(kind, "warning_general")
        return self.tr(key)

    def metric_needs_warning(self, original, data, key):
        if key == "true_peak":
            try:
                return float(data.get("true_peak")) > 0.0
            except (TypeError, ValueError):
                return False
        if key == "duration":
            try:
                old = float(original.get("duration"))
                new = float(data.get("duration"))
                return abs(new - old) > 0.1
            except (TypeError, ValueError):
                return False
        if key not in ("lufs", "lra"):
            return False
        pct = self.comparison_percent(original.get(key), data.get(key), key)
        threshold = 20.0 if key == "lufs" else 100.0
        return pct is not None and abs(pct) > threshold

    def show_warning_tooltip(self, event, message):
        self.hide_warning_tooltip()
        tip = tk.Toplevel(self.root)
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f"+{event.x_root + 14}+{event.y_root + 12}")
        label = ttk.Label(tip, text=message, justify="left", wraplength=420,
                          padding=8, relief="solid")
        label.pack()
        self._warning_tooltip = tip

    def hide_warning_tooltip(self, event=None):
        tip = getattr(self, "_warning_tooltip", None)
        if tip is not None:
            try:
                tip.destroy()
            except tk.TclError:
                pass
        self._warning_tooltip = None

    def show_final_view(self, view, update_status=False):
        self.final_view = view
        self.final_tree.master.pack_forget()
        self.final_text_frame.pack(fill="both", expand=True)
        self.final_text.configure(state="normal")
        self.final_text.delete("1.0", "end")
        self.final_text.tag_configure("positive", foreground="#20a34a")
        self.final_text.tag_configure("negative", foreground="#e04444")
        self.final_text.tag_configure("neutral", foreground="#888888")
        self.final_text.tag_configure("heading", font=("Segoe UI", 10, "bold"))
        for warning_tag in ("warning_duration", "warning_lufs", "warning_lra", "warning_peak"):
            self.final_text.tag_configure(warning_tag, foreground="#f0a020", font=("Segoe UI Symbol", 10, "bold"))
        warning_kinds = {
            "warning_duration": "duration",
            "warning_lufs": "lufs",
            "warning_lra": "lra",
            "warning_peak": "true_peak",
        }
        for warning_tag, warning_kind in warning_kinds.items():
            self.final_text.tag_bind(warning_tag, "<Enter>", lambda e: self.final_text.configure(cursor="hand2"))
            self.final_text.tag_bind(warning_tag, "<Leave>", lambda e: (self.final_text.configure(cursor=""), self.hide_warning_tooltip()))
            self.final_text.tag_bind(warning_tag, "<Motion>", lambda e, kind=warning_kind: self.show_warning_tooltip(e, self.warning_text(kind)))
        count = 0

        metric_rows = [
            (self.tr("duration"), "duration", lambda d: format_duration(d.get("duration"))),
            ("LUFS", "lufs", lambda d: format_number(d.get("lufs"), " LUFS")),
            ("True Peak", "true_peak", lambda d: format_number(d.get("true_peak"), " dBTP")),
            ("LRA, LU", "lra", lambda d: format_number(d.get("lra"), " LU")),
            (self.tr("bitrate"), "bitrate", lambda d: format_bitrate(d.get("bitrate"))),
            ("Sample rate" if self.language == "en" else "Частота дискретизации", "sample_rate", lambda d: f"{d.get('sample_rate')} Hz" if d.get("sample_rate") else "—"),
            ("Bit depth" if self.language == "en" else "Битность", "bit_depth", lambda d: f"{d.get('bit_depth')} bit" if d.get("bit_depth") else "—"),
            (self.tr("channels"), "channel_layout", lambda d: d.get("channel_layout") or "—"),
            (self.tr("codec"), "codec", lambda d: d.get("codec") or "—"),
        ]

        for record in self.original_records:
            original = record.get("analysis", {})
            if view == "original":
                filename, data, comparison = record.get("name", "—"), original, None
                title = self.tr("final_original_title")
            elif view == "replacement":
                filename, data, comparison = record.get("replacement_name"), record.get("replacement_analysis", {}), original
                title = self.tr("final_replacement_title")
            else:
                filename = Path(record["converted_path"]).name if record.get("converted_path") else None
                data = record.get("converted_analysis", {})
                # Automatic mode targets the original measurements; manual and
                # no-processing modes are compared with the submitted replacement.
                mode = record.get("conversion_mode", "manual")
                if mode == "automatic":
                    comparison = original
                    title = self.tr("final_output_title_auto")
                else:
                    comparison = record.get("replacement_analysis", {})
                    title = self.tr("final_output_title")
            if not filename or not data:
                continue

            count += 1
            self.final_text.insert("end", title + "\n", "heading")
            self.final_text.insert("end", f"{filename}\n", "heading")
            self.final_text.insert("end", "-" * min(max(len(filename), 30), 90) + "\n")
            for label, key, formatter in metric_rows:
                self.final_text.insert("end", f"{label}: {formatter(data)}")
                if comparison is not None and key in ("duration", "lufs", "true_peak", "lra", "bitrate"):
                    pct = self.comparison_percent(comparison.get(key), data.get(key), key)
                    if pct is not None:
                        tag = "positive" if pct > 0 else "negative" if pct < 0 else "neutral"
                        self.final_text.insert("end", f" ({pct:+.1f}%)", tag)
                warning_tag = None
                if key == "duration" and self.metric_needs_warning(original, data, key):
                    warning_tag = "warning_duration"
                elif key == "lufs" and self.metric_needs_warning(original, data, key):
                    warning_tag = "warning_lufs"
                elif key == "lra" and self.metric_needs_warning(original, data, key):
                    warning_tag = "warning_lra"
                elif key == "true_peak" and self.metric_needs_warning(original, data, key):
                    warning_tag = "warning_peak"
                if warning_tag:
                    self.final_text.insert("end", "  ✉", warning_tag)
                self.final_text.insert("end", "\n")
            self.final_text.insert("end", "\n")

        if update_status or count:
            self.final_info_label.configure(
                text=(f"{self.tr('final_report_ready')} {count}" if count else self.tr("no_final_results"))
            )
        self.final_text.configure(state="disabled")
        for key, button in self.final_view_buttons.items():
            button.state(["pressed"] if key == view else ["!pressed"])

    # ========================================================
    # НАСТРОЙКИ
    # ========================================================

    def create_settings_tab(self):
        self.settings_title = self.create_section_label(
            self.project_tab,
            self.tr("settings")
        )

        language_frame = ttk.Frame(self.project_tab)
        language_frame.pack(fill="x", pady=6)

        self.language_label = ttk.Label(
            language_frame,
            text=self.tr("language"),
            width=25
        )
        self.language_label.pack(side="left")

        self.language_combo = ttk.Combobox(
            language_frame,
            textvariable=self.language_var,
            values=("ru", "en"),
            state="readonly",
            width=15
        )
        self.language_combo.pack(side="left")

        self.language_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.toggle_language(self.language_var.get())
        )

        theme_frame = ttk.Frame(self.project_tab)
        theme_frame.pack(fill="x", pady=6)

        self.theme_label = ttk.Label(
            theme_frame,
            text=self.tr("theme"),
            width=25
        )
        self.theme_label.pack(side="left")

        self.theme_combo = ttk.Combobox(
            theme_frame,
            textvariable=self.theme_var,
            values=("dark", "light"),
            state="readonly",
            width=15
        )
        self.theme_combo.pack(side="left")

        self.theme_combo.bind(
            "<<ComboboxSelected>>",
            self.on_theme_changed
        )


    # ========================================================
    # ЖУРНАЛ
    # ========================================================

    def create_log_panel(self):
        self.log_frame = ttk.LabelFrame(
            self.main_frame,
            text=self.tr("log"),
            padding=5
        )
        self.log_frame.pack(fill="x", pady=(8, 0))

        self.log_text = tk.Text(
            self.log_frame,
            height=6,
            wrap="word",
            state="disabled",
            font=("Consolas", 9)
        )

        scroll = ttk.Scrollbar(
            self.log_frame,
            orient="vertical",
            command=self.log_text.yview
        )

        self.log_text.configure(yscrollcommand=scroll.set)

        self.log_text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.clear_log_button = ttk.Button(
            self.log_frame,
            text=self.tr("clear_log"),
            command=self.clear_log
        )
        self.clear_log_button.pack(anchor="e", pady=(4, 0))

    # ========================================================
    # ОБНОВЛЕНИЕ ПЕРЕВОДОВ
    # ========================================================

    def refresh_translations(self):
        self.root.title(f"{APP_NAME} v{APP_VERSION}")

        tabs = [
            (self.project_tab, "project"),
            (self.original_tab, "original_analysis"),
            (self.matching_tab, "matching"),
            (self.replacement_tab, "replacement_analysis"),
            (self.conversion_tab, "conversion"),
            (self.final_tab, "final_report"),
        ]

        for tab, key in tabs:
            self.notebook.tab(tab, text=self.tr(key))

        self.project_title.configure(text=self.tr("project"))
        self.project_scan_button.configure(text=self.tr("scan_originals"))
        self.project_info.configure(text=self.tr("project_guide"))
        self.original_analyze_button.configure(text=self.tr("analyze_originals"))

        self.replacement_folder_button.configure(
            text=self.tr("select_replacements")
        )

        self.analyze_replacements_button.configure(
            text=self.tr("analyze_replacements")
        )

        self.matching_info_label.configure(text=self.tr("matching_info"))
        self.conversion_info.configure(text=self.tr("conversion_info"))

        self.output_format_label.configure(text=self.tr("output_format"))

        self.conversion_mode_label.configure(
            text=self.tr("conversion_mode")
        )

        self.auto_radio.configure(text=self.tr("automatic"))
        self.manual_radio.configure(text=self.tr("manual"))
        self.no_processing_radio.configure(text=self.tr("no_processing"))

        self.manual_lufs_label.configure(text=self.tr("manual_lufs"))
        self.manual_peak_label.configure(text=self.tr("manual_peak"))
        self.target_lra_label.configure(text=self.tr("target_lra"))

        self.align_duration_check.configure(
            text=self.tr("align_duration")
        )

        self.conversion_button.configure(
            text=self.tr("start_conversion")
        )


        self.language_label.configure(text=self.tr("language"))
        self.theme_label.configure(text=self.tr("theme"))

        self.clear_log_button.configure(text=self.tr("clear_log"))
        self.log_frame.configure(text=self.tr("log"))

        self.language_var.set(self.language)
        self.theme_var.set(self.theme)

        self.refresh_tree_headings()
        self.refresh_final_headings()
        if self.original_analysis_completed:
            self.original_status_var.set(self.tr("ready"))
        if self.replacement_analysis_completed:
            self.replacement_status_var.set(self.tr("ready"))
        if self.conversion_completed:
            succeeded, total = self.last_conversion_counts
            self.conversion_status_var.set(
                f"{self.tr('conversion_done')} {succeeded} / {total}"
            )
        self.auto_lufs_display_var.set(self.tr("auto_value"))
        self.update_conversion_controls()
        for key, button in self.final_view_buttons.items():
            button.configure(text=self.tr({"original": "final_original", "replacement": "final_replacement", "output": "final_output"}[key]))

    def analysis_heading_label(self, column, fallback_key=None):
        compact_headings = {
            "name": ("Файл", "File"),
            "duration": ("Длительность", "Duration"),
            "lufs": ("LUFS", "LUFS"),
            "peak": ("True Peak", "True Peak"),
            "lra": ("LRA (LU)", "LRA (LU)"),
            "rate": ("Частота дискретизации", "Sample rate"),
            "depth": ("Битность", "Bit depth"),
            "bitrate": ("Битрейт", "Bitrate"),
            "channels": ("Каналы", "Channels"),
            "codec": ("Кодек", "Codec"),
        }
        if column in compact_headings:
            return compact_headings[column][0 if self.language == "ru" else 1]
        return self.tr(fallback_key) if fallback_key else column

    def refresh_final_headings(self):
        if not hasattr(self, "final_tree"):
            return
        for column, key in self.analysis_headers().items():
            self.final_tree.heading(
                column, text=self.analysis_heading_label(column, key)
            )

    def refresh_tree_headings(self):
        for column, key in self.analysis_headers().items():
            heading = self.analysis_heading_label(column, key)
            self.original_tree.heading(column, text=heading)
            self.replacement_tree.heading(column, text=heading)

        for column, key in [
            ("original", "original_file"),
            ("replacement", "replacement_file"),
            ("status", "status")
        ]:
            self.match_tree.heading(column, text=self.tr(key))

    # ========================================================
    # ТЕМЫ
    # ========================================================

    def apply_theme(self):
        if self.theme == "dark":
            background = "#202124"
            foreground = "#eeeeee"
            field = "#303134"
            selected = "#465b78"
            border = "#55585c"
        else:
            background = "#f0f0f0"
            foreground = "#202020"
            field = "#ffffff"
            selected = "#c8ddf5"
            border = "#c0c0c0"

        self.root.configure(bg=background)

        self.style.configure(
            ".",
            background=background,
            foreground=foreground,
            fieldbackground=field,
            bordercolor=border,
            lightcolor=border,
            darkcolor=border,
            troughcolor=field,
            font=("Segoe UI", 9)
        )

        self.style.configure("TFrame", background=background)

        self.style.configure(
            "TLabel",
            background=background,
            foreground=foreground
        )

        self.style.configure(
            "TButton",
            background=field,
            foreground=foreground,
            padding=6
        )

        self.style.map(
            "TButton",
            background=[("active", selected)]
        )

        self.style.configure(
            "TNotebook",
            background=background,
            bordercolor=border
        )

        self.style.configure(
            "TNotebook.Tab",
            background=field,
            foreground=foreground,
            padding=(10, 6)
        )

        self.style.map(
            "TNotebook.Tab",
            background=[("selected", selected)]
        )

        self.style.configure(
            "Treeview",
            background=field,
            foreground=foreground,
            fieldbackground=field,
            rowheight=32,
            bordercolor=border
        )

        self.style.map(
            "Treeview",
            background=[("selected", selected)],
            foreground=[("selected", foreground)]
        )

        self.style.configure(
            "TLabelframe",
            background=background,
            foreground=foreground
        )

        self.style.configure(
            "TLabelframe.Label",
            background=background,
            foreground=foreground
        )

        self.log_text.configure(bg=field, fg=foreground, insertbackground=foreground)
        if hasattr(self, "final_text"):
            self.final_text.configure(bg=field, fg=foreground, insertbackground=foreground)

    def on_theme_changed(self, event=None):
        self.theme = self.theme_var.get()
        self.apply_theme()
        self.save_settings()

    # ========================================================
    # ЖУРНАЛ
    # ========================================================

    def log(self, message):
        if not hasattr(self, "log_text"):
            return

        timestamp = datetime.now().strftime("%H:%M:%S")

        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    # ========================================================
    # ВЫБОР ПУТЕЙ
    # ========================================================

    def select_replacement_folder(self):
        if not self.original_records:
            messagebox.showwarning(APP_NAME, self.tr("scan_first"))
            return

        folder = filedialog.askdirectory(
            title=self.tr("replacement_folder"),
            initialdir=self.replacement_folder or str(BASE_DIR)
        )

        if not folder:
            return

        self.replacement_folder = folder
        self.save_settings()

        files = scan_audio_files(folder)

        if not files:
            messagebox.showwarning(
                APP_NAME,
                self.tr("no_replacement_files")
            )
            return

        self.replacement_files = files

        self.log(self.tr("log_replacements_found").format(count=len(files)))

        self.auto_match_replacements()

    def browse_ffmpeg(self):
        path = filedialog.askopenfilename(
            title=self.tr("select_ffmpeg"),
            filetypes=[(self.tr("all_files"), "*.*")]
        )

        if path:
            self.ffmpeg_path = path
            self.ffmpeg_var.set(path)
            self.save_settings()

    def browse_ffprobe(self):
        path = filedialog.askopenfilename(
            title=self.tr("select_ffprobe"),
            filetypes=[(self.tr("all_files"), "*.*")]
        )

        if path:
            self.ffprobe_path = path
            self.ffprobe_var.set(path)
            self.save_settings()

    # ========================================================
    # ПРОВЕРКА ИНСТРУМЕНТОВ
    # ========================================================

    def validate_analysis_tools(self):
        # Повторно считываем общие пути: основной ET мог быть изменён,
        # пока Conversion Tool оставался открытым.
        try:
            if SETTINGS_FILE.exists():
                latest = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
                if isinstance(latest, dict):
                    self.shared_settings = latest
                    self.ffmpeg_path = latest.get("ffmpeg_path", self.ffmpeg_path)
                    self.ffprobe_path = latest.get("ffprobe_path", self.ffprobe_path)
                    self.language = latest.get("language", self.language)
                    self.theme = latest.get("theme", self.theme)
                    self.ffmpeg_var.set(self.ffmpeg_path)
                    self.ffprobe_var.set(self.ffprobe_path)
        except Exception as exc:
            self.log(self.tr("log_settings_refresh_error").format(error=exc))

        if (
            not self.ffmpeg_path
            or not Path(self.ffmpeg_path).is_file()
        ):
            messagebox.showerror(
                self.tr("ffmpeg_missing"),
                self.tr("select_ffmpeg")
            )
            return False

        if (
            not self.ffprobe_path
            or not Path(self.ffprobe_path).is_file()
        ):
            messagebox.showerror(
                self.tr("ffprobe_missing"),
                self.tr("select_ffprobe")
            )
            return False

        return True

    # ========================================================
    # ОЧИСТКА ТАБЛИЦ
    # ========================================================

    @staticmethod
    def clear_tree(tree):
        tree.delete(*tree.get_children())

    # ========================================================
    # АНАЛИЗ ОРИГИНАЛОВ
    # ========================================================

    def start_original_scan(self):
        if self.worker_running:
            return
        if not EXPORTED_DIR.exists():
            messagebox.showerror(APP_NAME, self.tr("folder_missing"))
            self.log(self.tr("log_missing_folder").format(path=EXPORTED_DIR))
            return
        self.replacement_files = []
        self.analysis_cache = load_analysis_cache()
        self._legacy_original_cache = legacy_report_records(ORIGINAL_REPORT)
        self._legacy_replacement_cache = legacy_report_records(REPLACEMENT_REPORT)
        self.clear_tree(self.original_tree)
        self.clear_tree(self.match_tree)
        self.clear_tree(self.replacement_tree)
        self.clear_tree(self.final_tree)
        self.replacement_folder_button.configure(state="disabled")
        self.analyze_replacements_button.configure(state="disabled")
        self.original_analyze_button.configure(state="disabled")
        self.original_analysis_completed = False
        self.original_status_var.set(self.tr("scanning"))
        self.match_status_var.set(self.tr("not_scanned"))
        self.replacement_status_var.set(self.tr("not_scanned"))
        self.worker_running = True
        threading.Thread(target=self.original_scan_worker, daemon=True).start()

    def original_scan_worker(self):
        try:
            files = scan_audio_files(EXPORTED_DIR)
            if not files:
                self.events.put(("original_empty", None))
                return
            previous = {str(Path(r.get("path", "")).resolve()).casefold(): r
                        for r in self.original_records if r.get("path")}
            records = []
            cache = self.analysis_cache.setdefault("original", {})
            for index, file_path in enumerate(files, start=1):
                key = str(file_path.resolve()).casefold()
                fingerprint = file_fingerprint(file_path)
                old = previous.get(key, {})
                cached = cache.get(key, {})
                analysis = {}
                if cached and cached.get("fingerprint") == fingerprint:
                    analysis = cached.get("analysis", {})
                elif old.get("analysis") and old.get("_fingerprint") == fingerprint:
                    analysis = old.get("analysis", {})
                elif not cached and file_path.name.casefold() in self._legacy_original_cache:
                    analysis = self._legacy_original_cache[file_path.name.casefold()]
                    cache[key] = {"fingerprint": fingerprint, "analysis": analysis}
                record = {
                    "id": index, "name": file_path.name, "path": str(file_path),
                    "analysis": analysis, "_fingerprint": fingerprint,
                    "replacement_path": None, "replacement_name": None,
                    "replacement_analysis": {}, "converted_path": None,
                    "converted_analysis": {}, "status": "not_matched"
                }
                records.append(record)
            self.events.put(("original_scanned", records))
        except Exception as exc:
            self.events.put(("worker_error", str(exc)))

    def start_original_analysis(self):
        if self.worker_running:
            return
        if not self.original_records:
            messagebox.showwarning(APP_NAME, self.tr("scan_first"))
            return
        if not self.validate_analysis_tools():
            return
        already = [r for r in self.original_records if analysis_is_complete(r.get("analysis"))]
        analyze_all = False
        if already:
            choice = messagebox.askyesnocancel(APP_NAME, self.tr("analyze_existing_prompt"))
            if choice is None:
                return
            analyze_all = not choice
        self.clear_tree(self.original_tree)
        self.original_analyze_button.configure(state="disabled")
        self.original_status_var.set(self.tr("analyzing"))
        self.worker_running = True
        threading.Thread(target=self.original_analysis_worker, args=(analyze_all,), daemon=True).start()

    def original_analysis_worker(self, analyze_all=False):
        try:
            targets = self.original_records if analyze_all else [r for r in self.original_records if not analysis_is_complete(r.get("analysis"))]
            for index, record in enumerate(targets, start=1):
                record["analysis"] = analyze_audio(
                    self.ffmpeg_path, self.ffprobe_path, record["path"]
                )
                record["_fingerprint"] = file_fingerprint(record["path"])
                self.analysis_cache.setdefault("original", {})[str(Path(record["path"]).resolve()).casefold()] = {
                    "fingerprint": record["_fingerprint"], "analysis": record["analysis"]
                }
                save_analysis_cache(self.analysis_cache)
                self.events.put(("original_item", (record, index, max(1, len(targets)))))
            save_analysis_report(ORIGINAL_REPORT, "ORIGINAL AUDIO ANALYSIS", self.original_records)
            self.events.put(("original_done", self.original_records))
        except Exception as exc:
            self.events.put(("worker_error", str(exc)))

    def add_analysis_row(self, tree, filename, data):
        peak_display = format_number(data.get("true_peak"), " dBTP")
        lufs_display = format_number(data.get("lufs"), " LUFS")
        lra_display = format_number(data.get("lra"), " LU")
        duration_display = format_duration(data.get("duration"))
        if tree is getattr(self, "replacement_tree", None):
            original = next((r.get("analysis", {}) for r in self.original_records
                             if r.get("replacement_name") == filename), {})
            if self.metric_needs_warning(original, data, "duration"):
                duration_display += "  ✉"
            if self.metric_needs_warning(original, data, "lufs"):
                lufs_display += "  ✉"
            if self.metric_needs_warning(original, data, "lra"):
                lra_display += "  ✉"
            if self.metric_needs_warning(original, data, "true_peak"):
                peak_display += "  ✉"

        values = (
            filename,
            duration_display,
            lufs_display,
            peak_display,
            lra_display,
            (
                f"{data['sample_rate']} Hz"
                if data.get("sample_rate") else "—"
            ),
            (
                f"{data['bit_depth']} bit"
                if data.get("bit_depth") else "—"
            ),
            format_bitrate(data.get("bitrate")),
            data.get("channel_layout") or "—",
            data.get("codec") or "—",
        )

        tree.insert("", "end", values=values)

    # ========================================================
    # ОЧЕРЕДЬ ПОТОКОВ
    # ========================================================

    def process_queue(self):
        try:
            while True:
                event, payload = self.events.get_nowait()

                if event == "original_scanned":
                    self.original_records = payload
                    self.worker_running = False
                    cached_count = 0
                    for record in payload:
                        if record.get("analysis"):
                            cached_count += 1
                            self.add_analysis_row(self.original_tree, record["name"], record["analysis"])
                    self.original_analysis_completed = cached_count > 0
                    if cached_count:
                        self.replacement_folder_button.configure(state="normal")
                    self.original_status_var.set(f"{cached_count}/{len(payload)}" if cached_count else f"{len(payload)}")
                    self.original_analyze_button.configure(state="normal")
                    self.notebook.select(self.original_tab)
                    self.log(self.tr("log_original_scanned").format(count=len(payload)))

                elif event == "original_item":
                    record, index, total = payload

                    self.add_analysis_row(
                        self.original_tree,
                        record["name"],
                        record["analysis"]
                    )

                    self.original_status_var.set(
                        f"{self.tr('analyzing')} {index}/{total}"
                    )

                elif event == "original_done":
                    self.original_records = payload
                    self.worker_running = False
                    self.original_analysis_completed = True
                    self.clear_tree(self.original_tree)
                    for completed_record in payload:
                        if completed_record.get("analysis"):
                            self.add_analysis_row(self.original_tree, completed_record["name"], completed_record["analysis"])
                    save_analysis_cache(self.analysis_cache)

                    self.original_status_var.set(self.tr("ready"))

                    self.replacement_folder_button.configure(state="normal")
                    self.log(self.tr("scan_complete"))
                    self.log(f"{self.tr('report_saved')} {ORIGINAL_REPORT}")

                elif event == "original_empty":
                    self.worker_running = False
                    self.original_status_var.set(self.tr("not_scanned"))
                    self.original_analyze_button.configure(state="disabled")

                    messagebox.showwarning(
                        APP_NAME,
                        self.tr("no_originals")
                    )

                elif event == "replacement_item":
                    record, index, total = payload

                    self.add_analysis_row(
                        self.replacement_tree,
                        record["replacement_name"],
                        record["replacement_analysis"]
                    )

                    self.replacement_status_var.set(
                        f"{self.tr('analyzing')} {index}/{total}"
                    )

                elif event == "replacement_done":
                    self.worker_running = False
                    self.replacement_analysis_completed = True
                    self.replacement_status_var.set(self.tr("ready"))
                    self.on_replacement_analysis_done()

                elif event == "conversion_item":
                    index, total, filename, success, result_text = payload

                    self.conversion_status_var.set(
                        f"{index}/{total} — {filename}"
                    )

                    if success:
                        self.log(self.tr("log_converted").format(filename=filename))
                    else:
                        self.log(
                            self.tr("log_conversion_failed").format(
                                filename=filename, error=result_text
                            )
                        )

                elif event == "conversion_done":
                    self.worker_running = False

                    succeeded, failed, final_records = payload
                    self.conversion_completed = True
                    self.last_conversion_counts = (succeeded, succeeded + failed)

                    self.refresh_final_table()

                    self.conversion_status_var.set(
                        f"{self.tr('conversion_done')} "
                        f"{succeeded} / {succeeded + failed}"
                    )

                    self.log(self.tr("log_conversion_finished").format(
                        success=succeeded, failed=failed
                    ))

                    self.log(
                        f"{self.tr('final_report_saved')} {FINAL_REPORT}"
                    )

                    self.notebook.select(self.final_tab)

                    messagebox.showinfo(APP_NAME, self.tr("conversion_success_message"))

                elif event == "worker_error":
                    self.worker_running = False
                    self.log(self.tr("log_worker_error").format(error=payload))
                    messagebox.showerror(APP_NAME, str(payload))

        except queue.Empty:
            pass

        if self.root.winfo_exists():
            self.root.after(100, self.process_queue)

    # ========================================================
    # АВТОМАТИЧЕСКОЕ СОПОСТАВЛЕНИЕ
    # ========================================================

    @staticmethod
    def group_by_stem(files):
        groups = {}

        for file_path in files:
            key = Path(file_path).stem.casefold()
            groups.setdefault(key, []).append(file_path)

        return groups

    def auto_match_replacements(self):
        original_groups = self.group_by_stem([
            Path(record["name"])
            for record in self.original_records
        ])

        replacement_groups = self.group_by_stem(self.replacement_files)

        duplicate_detected = False

        for record in self.original_records:
            record["replacement_path"] = None
            record["replacement_name"] = None
            record["replacement_analysis"] = {}
            record["converted_path"] = None
            record["converted_analysis"] = {}
            record["conversion_status"] = None

            key = Path(record["name"]).stem.casefold()

            originals_same = original_groups.get(key, [])
            replacements_same = replacement_groups.get(key, [])

            if (
                len(originals_same) == 1
                and len(replacements_same) == 1
            ):
                replacement = replacements_same[0]

                record["replacement_path"] = str(replacement)
                record["replacement_name"] = replacement.name
                repl_key = str(replacement.resolve()).casefold()
                repl_fp = file_fingerprint(replacement)
                cached_repl = self.analysis_cache.setdefault("replacement", {}).get(repl_key, {})
                if cached_repl and cached_repl.get("fingerprint") == repl_fp:
                    record["replacement_analysis"] = cached_repl.get("analysis", {})
                elif not cached_repl and replacement.name.casefold() in self._legacy_replacement_cache:
                    record["replacement_analysis"] = self._legacy_replacement_cache[replacement.name.casefold()]
                    self.analysis_cache.setdefault("replacement", {})[repl_key] = {
                        "fingerprint": repl_fp, "analysis": record["replacement_analysis"]
                    }
                record["_replacement_fingerprint"] = repl_fp
                record["status"] = "matched"

            elif len(originals_same) > 1 or len(replacements_same) > 1:
                record["status"] = "ambiguous"
                duplicate_detected = True

            else:
                record["status"] = "not_matched"

        save_analysis_cache(self.analysis_cache)
        self.refresh_matching_table()
        self.refresh_replacement_table()
        self.replacement_analysis_completed = any(
            analysis_is_complete(r.get("replacement_analysis")) for r in self.original_records
        )

        if duplicate_detected:
            messagebox.showwarning(
                APP_NAME,
                self.tr("duplicate_warning")
            )

        self.log(self.tr("log_matching_complete").format(
            matched=self.count_matches(), total=len(self.original_records)
        ))

    def count_matches(self):
        return sum(
            1 for record in self.original_records
            if record.get("replacement_path")
        )

    def refresh_matching_table(self):
        self.clear_tree(self.match_tree)

        for record in self.original_records:
            status_key = {
                "matched": "matched",
                "not_matched": "unmatched",
                "ambiguous": "ambiguous",
                "analyzed": "matched",
            }.get(record.get("status"), "unmatched")

            self.match_tree.insert(
                "",
                "end",
                values=(
                    record["name"],
                    record.get("replacement_name") or "—",
                    self.tr(status_key)
                )
            )

        total = len(self.original_records)
        matched = self.count_matches()
        unmatched = total - matched

        self.match_status_var.set(
            f"{self.tr('matched_count')}: {matched} / {total} "
            f"| {self.tr('unmatched_count')}: {unmatched}"
        )

        self.analyze_replacements_button.configure(
            state="normal" if matched else "disabled"
        )

    # ========================================================
    # АНАЛИЗ ЗАМЕН
    # ========================================================

    def start_replacement_analysis(self):
        if self.worker_running:
            return

        # Always rescan the currently selected replacement folder immediately
        # before analysis. The folder may have received new files since the
        # user initially selected it; relying only on self.replacement_files
        # leaves the matching list stale and silently skips those files.
        if self.replacement_folder:
            replacement_dir = Path(self.replacement_folder)
            if not replacement_dir.is_dir():
                messagebox.showwarning(
                    APP_NAME,
                    self.tr("no_replacement_files")
                )
                return

            fresh_files = scan_audio_files(replacement_dir)
            if not fresh_files:
                self.replacement_files = []
                self.auto_match_replacements()
                messagebox.showwarning(
                    APP_NAME,
                    self.tr("no_replacement_files")
                )
                return

            old_paths = {str(Path(p).resolve()).casefold() for p in self.replacement_files}
            new_paths = {str(Path(p).resolve()).casefold() for p in fresh_files}
            added_count = len(new_paths - old_paths)
            removed_count = len(old_paths - new_paths)
            self.replacement_files = fresh_files

            # Rebuild matches so newly discovered files are associated with
            # their originals and valid cached analyses are restored by path
            # and fingerprint. Existing successful analyses remain reusable.
            self.auto_match_replacements()
            if added_count or removed_count:
                self.log(
                    f"Replacement folder refreshed: {len(fresh_files)} audio files "
                    f"({added_count} new, {removed_count} removed)."
                )

        matched = [
            record for record in self.original_records
            if record.get("replacement_path")
        ]

        if not matched:
            messagebox.showwarning(
                APP_NAME,
                self.tr("nothing_to_analyze")
            )
            return

        if not self.validate_analysis_tools():
            return

        already = [r for r in matched if analysis_is_complete(r.get("replacement_analysis"))]
        analyze_all = False
        if already:
            choice = messagebox.askyesnocancel(APP_NAME, self.tr("analyze_existing_prompt"))
            if choice is None:
                return
            analyze_all = not choice
        self.clear_tree(self.replacement_tree)
        for record in matched:
            if analysis_is_complete(record.get("replacement_analysis")) and not analyze_all:
                self.add_analysis_row(self.replacement_tree, record["replacement_name"], record["replacement_analysis"])

        self.worker_running = True
        self.replacement_analysis_completed = False
        self.replacement_status_var.set(self.tr("analyzing"))

        self.analyze_replacements_button.configure(state="disabled")

        self.log(self.tr("log_start_replacement").format(count=len(matched)))

        threading.Thread(
            target=self.replacement_analysis_worker,
            args=(matched, analyze_all),
            daemon=True
        ).start()

    def replacement_analysis_worker(self, records, analyze_all=False):
        try:
            targets = records if analyze_all else [r for r in records if not analysis_is_complete(r.get("replacement_analysis"))]
            for index, record in enumerate(targets, start=1):
                analysis = analyze_audio(
                    self.ffmpeg_path,
                    self.ffprobe_path,
                    record["replacement_path"]
                )

                record["replacement_analysis"] = analysis
                record["_replacement_fingerprint"] = file_fingerprint(record["replacement_path"])
                repl_key = str(Path(record["replacement_path"]).resolve()).casefold()
                self.analysis_cache.setdefault("replacement", {})[repl_key] = {
                    "fingerprint": record["_replacement_fingerprint"], "analysis": analysis
                }
                save_analysis_cache(self.analysis_cache)
                self.events.put((
                    "replacement_item",
                    (record, index, max(1, len(targets)))
                ))

            self.events.put(("replacement_done", None))

        except Exception as exc:
            self.events.put(("worker_error", str(exc)))

    def on_replacement_analysis_done(self):
        matched = [
            record for record in self.original_records
            if record.get("replacement_path")
        ]

        save_analysis_report(
            REPLACEMENT_REPORT,
            "REPLACEMENT AUDIO ANALYSIS",
            [
                {
                    "name": record["replacement_name"],
                    "analysis": record.get("replacement_analysis", {})
                }
                for record in matched
            ]
        )

        for record in matched:
            original_duration = record.get("analysis", {}).get("duration")
            replacement_duration = record.get(
                "replacement_analysis", {}
            ).get("duration")

            if (
                original_duration is not None
                and replacement_duration is not None
            ):
                record["duration_difference"] = (
                    replacement_duration - original_duration
                )
            else:
                record["duration_difference"] = None

            record["status"] = "analyzed"

        save_comparison_report(
            COMPARISON_REPORT,
            self.original_records
        )

        self.refresh_replacement_table()
        self.refresh_matching_table()

        self.analyze_replacements_button.configure(state="normal")

        self.log(self.tr("replacement_scan_complete"))
        self.log(f"{self.tr('report_saved')} {REPLACEMENT_REPORT}")
        self.log(f"{self.tr('report_saved')} {COMPARISON_REPORT}")

        self.notebook.select(self.replacement_tab)

        mismatches = []
        for record in matched:
            original_duration = record.get("analysis", {}).get("duration")
            replacement_duration = record.get("replacement_analysis", {}).get("duration")
            if (original_duration is not None and replacement_duration is not None
                    and abs(replacement_duration - original_duration) > 0.1):
                mismatches.append(
                    f"{record.get('replacement_name') or record['name']}: "
                    f"original {original_duration:.2f}s / replacement {replacement_duration:.2f}s "
                    f"(difference {replacement_duration-original_duration:+.2f}s)"
                )

        if mismatches:
            if self.language == "ru":
                heading = (
                    "Обнаружены замены с отличающейся длительностью (более 0,1 секунды):\n\n"
                    + "\n".join(mismatches)
                    + "\n\nРекомендуется заменить их файлами той же длительности, а для адаптивной музыки — по возможности и того же темпа.\n\n"
                    "Для быстрого исправления можно включить «Выровнять длительность по оригиналу» на вкладке «Преобразование»: лишнее будет обрезано, недостающее время заполнится тишиной."
                )
            else:
                heading = (
                    "Replacement files differ in duration by more than 0.1 seconds:\n\n"
                    + "\n".join(mismatches)
                    + "\n\nReplace them with files matching the original duration; for adaptive music, matching the tempo is also recommended.\n\n"
                    "As a quick fix, enable ‘Align duration to original’ on the Conversion tab: excess audio will be trimmed or silence added at the end."
                )
            messagebox.showwarning(APP_NAME, heading)
        else:
            messagebox.showinfo(APP_NAME, self.tr("replacement_scan_complete"))

        # Предупреждение показываем только для Stereo → Mono.
        stereo_to_mono = []
        mono_to_stereo = []
        for record in matched:
            original_channels = record.get("analysis", {}).get("channels")
            replacement_channels = record.get("replacement_analysis", {}).get("channels")
            if original_channels == 2 and replacement_channels == 1:
                stereo_to_mono.append(record.get("replacement_name") or record.get("name", "N/A"))
            elif original_channels == 1 and replacement_channels == 2:
                mono_to_stereo.append(record.get("replacement_name") or record.get("name", "N/A"))

        if stereo_to_mono:
            messagebox.showwarning(
                APP_NAME,
                self.tr("warning_channels") + "\n\n" + "\n".join(stereo_to_mono)
            )
        if mono_to_stereo:
            messagebox.showinfo(
                APP_NAME,
                self.tr("info_channels_mono") + "\n\n" + "\n".join(mono_to_stereo)
            )

    def refresh_replacement_table(self):
        self.clear_tree(self.replacement_tree)

        for record in self.original_records:
            analysis = record.get("replacement_analysis", {})

            if not analysis_is_complete(analysis):
                continue

            self.add_analysis_row(
                self.replacement_tree,
                record["replacement_name"],
                analysis
            )

    # ========================================================
    # ПОДГОТОВКА К ПРЕОБРАЗОВАНИЮ
    # ========================================================

    def get_conversion_records(self):
        result = []

        for record in self.original_records:
            if not record.get("replacement_path"):
                continue

            if not record.get("replacement_analysis"):
                continue

            if record["replacement_analysis"].get("error"):
                continue

            result.append(record)

        return result

    # ========================================================
    # ПРЕОБРАЗОВАНИЕ
    # ========================================================

    def start_conversion(self):
        if self.worker_running:
            return
        records = self.get_conversion_records()
        if not records:
            messagebox.showwarning(APP_NAME, self.tr("conversion_no_files"))
            return
        if not self.validate_analysis_tools():
            return

        mode = self.conversion_mode_var.get()
        target_lra = parse_numeric(self.target_lra_var.get())
        target_lufs = None
        target_peak = None

        if mode != "none":
            if target_lra is None or not 1 <= target_lra <= 50:
                messagebox.showerror(APP_NAME, self.tr("invalid_values") + "\nLRA must be between 1 and 50 LU.")
                return
            if mode == "manual":
                target_lufs = parse_numeric(self.manual_lufs_var.get())
                target_peak = parse_numeric(self.manual_peak_var.get())
                if target_lufs is None or target_peak is None:
                    messagebox.showerror(APP_NAME, self.tr("invalid_values"))
                    return
                if target_peak > 0:
                    messagebox.showerror(APP_NAME, self.tr("invalid_peak"))
                    return
            elif mode == "automatic":
                target_peak = AUTOMATIC_TRUE_PEAK
                missing = [r["name"] for r in records if r.get("analysis", {}).get("lufs") is None]
                if missing:
                    messagebox.showwarning(APP_NAME, self.tr("automatic_missing") + "\n\n" + "\n".join(missing[:15]))
                    return

        if not self.ffmpeg_path or not Path(self.ffmpeg_path).is_file():
            messagebox.showerror(APP_NAME, self.tr("ffmpeg_missing"))
            return
        if not self.ffprobe_path or not Path(self.ffprobe_path).is_file():
            messagebox.showerror(APP_NAME, self.tr("ffprobe_missing"))
            return
        if not messagebox.askyesno(APP_NAME, self.tr("conversion_confirm")):
            return

        settings = {
            "mode": mode,
            "manual_lufs": target_lufs,
            "manual_peak": target_peak,
            "target_lra": target_lra if mode != "none" else None,
            "align_duration": self.align_duration_var.get(),
            "ffmpeg": self.ffmpeg_path,
            "ffprobe": self.ffprobe_path,
        }
        self.clear_tree(self.final_tree) if hasattr(self, "final_tree") else None
        self.worker_running = True
        self.conversion_completed = False
        self.conversion_status_var.set(self.tr("analyzing"))
        self.notebook.select(self.conversion_tab)
        threading.Thread(target=self.conversion_worker, args=(records, settings), daemon=True).start()

    def conversion_worker(self, records, settings):
        succeeded = 0
        failed = 0

        report_lines = [
            APP_NAME,
            "CONVERSION REPORT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 76,
            "",
        ]

        try:
            CONVERTED_DIR.mkdir(parents=True, exist_ok=True)
            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            pass_measurements = []
            used_names = set()

            for index, record in enumerate(records, start=1):
                original = record.get("analysis", {})

                if settings["mode"] == "automatic":
                    target_lufs = original.get("lufs")
                    target_peak = AUTOMATIC_TRUE_PEAK
                elif settings["mode"] == "manual":
                    target_lufs = settings["manual_lufs"]
                    target_peak = settings["manual_peak"]
                else:
                    target_lufs = None
                    target_peak = None
                target_lra = settings.get("target_lra")

                source = Path(record["replacement_path"])

                output_stem = safe_filename(
                    Path(record["name"]).stem
                )

                output_name = output_stem + ".vba"

                if output_name.casefold() in used_names:
                    output_name = (
                        output_stem
                        + f"_{record['id']}"
                        + ".vba"
                    )

                used_names.add(output_name.casefold())

                output_path = CONVERTED_DIR / output_name

                try:
                    # 1. Преобразуем пользовательский файл.
                    if settings["mode"] == "none":
                        pass1_stats = convert_audio_file_without_processing(
                            settings["ffmpeg"], source, output_path, original,
                            settings["align_duration"], settings["ffprobe"]
                        )
                    else:
                        pass1_stats = convert_audio_file(
                            settings["ffmpeg"], source, output_path, original,
                            target_lufs, target_peak, target_lra,
                            settings["align_duration"],
                            record.get("replacement_analysis", {}).get("duration")
                        )
                    record["conversion_mode"] = settings["mode"]
                    record["two_pass_measurements"] = pass1_stats
                    pass_measurements.append({
                        "original": record["name"],
                        "replacement": record.get("replacement_name"),
                        "output": output_name,
                        "target_lufs": target_lufs,
                        "target_true_peak_dbtp": target_peak,
                        "target_lra_lu": target_lra,
                        "target_channels": original.get("channels"),
                        "conversion_mode": settings["mode"],
                        "two_pass_measurements": pass1_stats
                    })
                    record["converted_path"] = str(output_path)

                    # 2. Сразу анализируем готовый файл.
                    final_analysis = analyze_audio(
                        settings["ffmpeg"],
                        settings["ffprobe"],
                        output_path
                    )

                    record["converted_analysis"] = final_analysis

                    # Ошибка FFprobe означает, что итоговый файл
                    # нельзя считать успешно проверенным.
                    if final_analysis.get("error"):
                        raise RuntimeError(
                            "Output analysis failed: "
                            + str(final_analysis["error"])
                        )

                    record["conversion_status"] = "converted"

                    succeeded += 1

                    report_lines.extend([
                        "=" * 76,
                        f"Original: {record['name']}",
                        f"Replacement: {record['replacement_name']}",
                        f"Output: {output_name}",
                        f"Mode: {settings['mode']}",
                        f"Target LUFS: {target_lufs}",
                        f"Target True Peak: {target_peak} dBTP",
                        f"Target LRA: {target_lra if target_lra is not None else 'N/A'} LU",
                        f"Processing mode: {settings['mode']}",
                        f"Normalization: {pass1_stats.get('second_pass_normalization_type', 'not applied')}",
                        f"Duration alignment: {settings['align_duration']}",
                        f"Target channels: {original.get('channels')}",
                        "",
                        "[ORIGINAL]",
                        analysis_record_to_text(
                            record["name"],
                            original
                        ),
                        "",
                        "[REPLACEMENT]",
                        analysis_record_to_text(
                            record["replacement_name"],
                            record.get("replacement_analysis", {})
                        ),
                        "",
                        "[FINAL OUTPUT]",
                        analysis_record_to_text(
                            output_name,
                            final_analysis
                        ),
                        "",
                        "Status: SUCCESS",
                        "",
                    ])

                    self.events.put((
                        "conversion_item",
                        (
                            index,
                            len(records),
                            output_name,
                            True,
                            ""
                        )
                    ))

                except Exception as exc:
                    record["conversion_status"] = "error"
                    record["conversion_error"] = str(exc)

                    failed += 1

                    report_lines.extend([
                        "=" * 76,
                        f"Original: {record['name']}",
                        f"Replacement: {record['replacement_name']}",
                        f"Output: {output_name}",
                        "Status: FAILED",
                        f"Error: {exc}",
                        "",
                    ])

                    self.events.put((
                        "conversion_item",
                        (
                            index,
                            len(records),
                            output_name,
                            False,
                            str(exc)
                        )
                    ))

            report_lines.extend([
                "=" * 76,
                f"Successful: {succeeded}",
                f"Failed: {failed}",
            ])

            CONVERSION_REPORT.write_text(
                "\n".join(report_lines), encoding="utf-8"
            )
            TWO_PASS_JSON.write_text(
                json.dumps({
                    "generated": datetime.now().isoformat(timespec="seconds"),
                    "method": "FFmpeg loudnorm two-pass; linear preferred with automatic dynamic fallback",
                    "files": pass_measurements
                }, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )

            successful_records = [
                record for record in records
                if record.get("conversion_status") == "converted"
            ]

            save_final_report(FINAL_REPORT, successful_records)

            self.events.put((
                "conversion_done",
                (
                    succeeded,
                    failed,
                    successful_records
                )
            ))

        except Exception as exc:
            self.events.put(("worker_error", str(exc)))

    # ========================================================
    # ЗАКРЫТИЕ
    # ========================================================

    def on_close(self):
        if self.worker_running:
            if not messagebox.askyesno(
                APP_NAME,
                self.tr("close_confirm")
            ):
                return

        self.save_settings()
        self.root.destroy()


# ============================================================
# ЗАПУСК
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    app = MExMTFCCT(root)
    root.mainloop()