import os
import threading
from pathlib import Path

import customtkinter as ctk
from dotenv import load_dotenv

import config as cfg
from scanner import scan_desktop
from ai_classifier import classify_files
from organizer import execute_app_organization, execute_file_archiving

load_dotenv()

CONFIG_PATH = Path(__file__).parent / "config.yaml"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("桌面一键整理")
        self.geometry("620x460")
        self.resizable(False, False)

        self._config = cfg.get_config(CONFIG_PATH)
        self._ai_result: dict | None = None

        self._build_main_view()

    # ── View 1: Main Control Panel ──────────────────────────────────────────

    def _build_main_view(self):
        self._clear()

        frm = ctk.CTkFrame(self)
        frm.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frm, text="桌面一键整理", font=("", 22, "bold")).pack(pady=(16, 4))

        # Path row
        path_frm = ctk.CTkFrame(frm, fg_color="transparent")
        path_frm.pack(fill="x", padx=12, pady=8)

        ctk.CTkLabel(path_frm, text="桌面:", width=50).grid(row=0, column=0, sticky="w")
        self._desktop_var = ctk.StringVar(value=self._config["desktop_dir"])
        ctk.CTkEntry(path_frm, textvariable=self._desktop_var, width=380).grid(row=0, column=1, padx=4)

        ctk.CTkLabel(path_frm, text="归档到:", width=60).grid(row=1, column=0, sticky="w", pady=4)
        self._archive_var = ctk.StringVar(value=self._config["archive_dir"])
        ctk.CTkEntry(path_frm, textvariable=self._archive_var, width=380).grid(row=1, column=1, padx=4)

        # Buttons
        btn_frm = ctk.CTkFrame(frm, fg_color="transparent")
        btn_frm.pack(pady=20)

        ctk.CTkButton(
            btn_frm, text="扫描 & AI 分析", width=200, height=44,
            command=self._start_ai_analysis,
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            btn_frm, text="一键执行（按已有规则）", width=200, height=44,
            fg_color="#2a7a2a", hover_color="#1f5e1f",
            command=self._quick_execute,
        ).grid(row=0, column=1, padx=10)

        self._status_label = ctk.CTkLabel(frm, text="", text_color="gray")
        self._status_label.pack(pady=4)

        if CONFIG_PATH.exists():
            import time
            mtime = CONFIG_PATH.stat().st_mtime
            ts = time.strftime("%Y-%m-%d", time.localtime(mtime))
            self._status_label.configure(text=f"上次保存规则：{ts}")

    # ── View 2: AI Suggestion Preview ───────────────────────────────────────

    def _build_preview_view(self, ai_result: dict):
        self._clear()
        self._ai_result = ai_result

        frm = ctk.CTkFrame(self)
        frm.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frm, text="AI 建议分类预览", font=("", 18, "bold")).pack(pady=(12, 8))

        scroll = ctk.CTkScrollableFrame(frm, height=300)
        scroll.pack(fill="both", expand=True, padx=8)

        # App categories
        ctk.CTkLabel(scroll, text="操作 A：App 快捷方式分组", font=("", 13, "bold"),
                     text_color="#4da6ff").pack(anchor="w", pady=(4, 2))
        for cat, names in ai_result.get("app_categories", {}).items():
            if names:
                row = f"  📁 {cat}\\   [{len(names)} 个]  " + " / ".join(names[:3])
                if len(names) > 3:
                    row += f" ...+{len(names)-3}"
                ctk.CTkLabel(scroll, text=row, anchor="w").pack(anchor="w")

        ctk.CTkLabel(scroll, text="操作 B：散文件归档", font=("", 13, "bold"),
                     text_color="#4da6ff").pack(anchor="w", pady=(12, 2))
        for proj, names in ai_result.get("project_files", {}).items():
            if names:
                row = f"  📁 {proj}\\   [{len(names)} 个]  " + " / ".join(names[:3])
                if len(names) > 3:
                    row += f" ...+{len(names)-3}"
                ctk.CTkLabel(scroll, text=row, anchor="w").pack(anchor="w")

        btn_frm = ctk.CTkFrame(frm, fg_color="transparent")
        btn_frm.pack(pady=12)

        ctk.CTkButton(
            btn_frm, text="确认并保存规则", width=180, height=40,
            command=self._confirm_and_save,
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            btn_frm, text="取消", width=100, height=40,
            fg_color="gray40", hover_color="gray30",
            command=self._build_main_view,
        ).grid(row=0, column=1, padx=10)

    # ── View 3: Completion Report ────────────────────────────────────────────

    def _build_report_view(self, app_result: dict, file_result: dict):
        self._clear()

        frm = ctk.CTkFrame(self)
        frm.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(frm, text="整理完成", font=("", 20, "bold")).pack(pady=(20, 12))

        app_moved = len(app_result.get("moved", []))
        app_skip = len(app_result.get("skipped", []))
        file_moved = len(file_result.get("moved", []))
        file_skip = len(file_result.get("skipped", []))

        for line, color in [
            (f"✅  App 快捷方式  移动 {app_moved} 个", "#4caf50"),
            (f"✅  散文件归档    移动 {file_moved} 个", "#4caf50"),
            (f"⏭️  跳过           {app_skip + file_skip} 个（权限错误/已存在）", "gray"),
        ]:
            ctk.CTkLabel(frm, text=line, font=("", 14), text_color=color).pack(pady=3)

        btn_frm = ctk.CTkFrame(frm, fg_color="transparent")
        btn_frm.pack(pady=20)

        ctk.CTkButton(
            btn_frm, text="打开归档目录", width=160, height=40,
            command=self._open_archive,
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            btn_frm, text="返回", width=100, height=40,
            fg_color="gray40", hover_color="gray30",
            command=self._build_main_view,
        ).grid(row=0, column=1, padx=10)

    # ── Actions ──────────────────────────────────────────────────────────────

    def _start_ai_analysis(self):
        if hasattr(self, "_status_label"):
            self._status_label.configure(text="扫描中...", text_color="white")
        threading.Thread(target=self._run_ai_analysis, daemon=True).start()

    def _run_ai_analysis(self):
        try:
            desktop = Path(self._desktop_var.get())
            scan = scan_desktop(desktop, self._config["system_whitelist"])
            self.after(0, lambda: self._status_label.configure(text="调用 AI 分析中...", text_color="white"))
            result = classify_files(
                shortcuts=scan["shortcuts"],
                files=scan["files"],
                project_keywords=self._config["project_keywords"],
                app_categories=self._config["app_categories"],
            )
            self.after(0, lambda: self._build_preview_view(result))
        except Exception as e:
            err = str(e)
            def _show_error():
                if hasattr(self, "_status_label"):
                    self._status_label.configure(
                        text=f"失败：{err}，请检查路径或手动编辑 config.yaml",
                        text_color="red"
                    )
            self.after(0, _show_error)

    def _confirm_and_save(self):
        if self._ai_result is None:
            return
        self._config["archive_dir"] = self._archive_var.get()
        self._config["desktop_dir"] = self._desktop_var.get()
        self._config["_ai_app_categories"] = self._ai_result.get("app_categories", {})
        self._config["_ai_project_files"] = self._ai_result.get("project_files", {})
        cfg.save_config(self._config, CONFIG_PATH)
        self._execute(self._ai_result)

    def _quick_execute(self):
        if not CONFIG_PATH.exists():
            self._status_label.configure(
                text="未找到规则文件，请先运行 AI 分析", text_color="orange"
            )
            return
        saved = cfg.load_config(CONFIG_PATH)
        ai_result = {
            "app_categories": saved.get("_ai_app_categories", {}),
            "project_files": saved.get("_ai_project_files", {}),
        }
        self._execute(ai_result)

    def _execute(self, ai_result: dict):
        desktop = Path(self._desktop_var.get())
        archive = Path(self._archive_var.get())
        scan = scan_desktop(desktop, self._config["system_whitelist"])

        app_result = execute_app_organization(
            desktop_dir=desktop,
            shortcuts=scan["shortcuts"],
            app_category_map=ai_result.get("app_categories", {}),
        )
        file_result = execute_file_archiving(
            archive_root=archive,
            files=scan["files"],
            project_file_map=ai_result.get("project_files", {}),
        )
        self._build_report_view(app_result, file_result)

    def _open_archive(self):
        import subprocess
        archive_win = self._archive_var.get()
        try:
            subprocess.Popen(["explorer.exe", archive_win])
        except Exception:
            pass

    def _clear(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    app = App()
    app.mainloop()
