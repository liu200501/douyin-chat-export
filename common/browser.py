"""跨平台 Playwright 浏览器路径探测。

Windows 上优先复用系统已安装的 Chrome / Edge，省去 Playwright 自带 Chromium
的几百 MB 下载；找不到时返回 None，让 Playwright 回退到它自己下载的 Chromium。

用法：
    from common.browser import launch_options
    ctx = await pw.chromium.launch_persistent_context(dir, **launch_options(headless=True))
    browser = await pw.chromium.launch(**launch_options(headless=True))
"""
import os
import shutil
import sys

# Windows 下 Chrome / Edge 的常见安装路径（按优先级）
_WINDOWS_CANDIDATES = [
    os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"),
                 "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                 "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""),
                 "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"),
                 "Microsoft", "Edge", "Application", "msedge.exe"),
    os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
                 "Microsoft", "Edge", "Application", "msedge.exe"),
]


def find_system_browser() -> str | None:
    """返回系统浏览器可执行文件的绝对路径；找不到返回 None。"""
    if sys.platform != "win32":
        # macOS / Linux 上让 Playwright 用自带 Chromium，行为不变。
        return None

    # 环境变量可显式指定，便于用户自定义安装位置
    override = os.environ.get("CHROME_PATH") or os.environ.get("BROWSER_PATH")
    if override and os.path.isfile(override):
        return override

    for path in _WINDOWS_CANDIDATES:
        if path and os.path.isfile(path):
            return path

    # PATH 里的 chrome / msedge（便携版场景）
    for name in ("chrome", "msedge"):
        found = shutil.which(name)
        if found and os.path.isfile(found):
            return found
    return None


def launch_options(*, headless: bool = True) -> dict:
    """返回可直接展开给 chromium.launch* 的关键字参数字典。

    显式设置 executable_path 时，系统浏览器始终以 headless 参数运行；
    未找到系统浏览器时不传该键，Playwright 使用自带 Chromium。
    """
    opts: dict = {"headless": headless, "args": ["--disable-blink-features=AutomationControlled"]}
    browser = find_system_browser()
    if browser:
        opts["executable_path"] = browser
    return opts
