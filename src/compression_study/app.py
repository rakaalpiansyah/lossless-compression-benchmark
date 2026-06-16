from __future__ import annotations

import os
import shutil
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from .algorithms import ALGORITHMS
from .models import CompressionResult
from .service import CompressionService
from .utils import format_bytes


APP_TITLE = "JPEG Compression Lab"
MINIMUM_FILES = 10
ROOT_DIR = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT_DIR / "outputs"


class CompressionStudyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1360x860")
        self.minsize(1180, 760)

        self.service = CompressionService(OUTPUT_DIR)
        self.selected_files: list[Path] = []
        self.results: list[CompressionResult] = []
        self.result_by_item: dict[str, CompressionResult] = {}
        self.original_photo: ImageTk.PhotoImage | None = None
        self.compressed_photo: ImageTk.PhotoImage | None = None

        self._configure_style()
        self._build_layout()
        self.compress_button.state(["disabled"])

    def _configure_style(self) -> None:
        self.configure(bg="#eef2f7")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background="#f1f5f9", foreground="#0f172a")
        style.configure("App.TFrame", background="#f1f5f9")
        style.configure("Header.TFrame", background="#1e293b")
        style.configure("HeaderTitle.TLabel", background="#1e293b", foreground="#f8fafc", font=("Segoe UI", 24, "bold"))
        style.configure("HeaderSub.TLabel", background="#1e293b", foreground="#cbd5e1", font=("Segoe UI", 11))
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("CardTitle.TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 14, "bold"))
        style.configure("Muted.TLabel", background="#ffffff", foreground="#64748b", font=("Segoe UI", 10))
        style.configure("Body.TLabel", background="#ffffff", foreground="#334155", font=("Segoe UI", 11))
        style.configure("Metric.TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 20, "bold"))
        style.configure("Best.TLabel", background="#ffffff", foreground="#059669", font=("Segoe UI", 18, "bold"))
        
        style.configure("Primary.TButton", background="#3b82f6", foreground="#ffffff", font=("Segoe UI", 11, "bold"), padding=(16, 10))
        style.map("Primary.TButton", background=[("active", "#2563eb"), ("disabled", "#94a3b8")])
        style.configure("Secondary.TButton", background="#e2e8f0", foreground="#1e293b", font=("Segoe UI", 10), padding=(14, 9))
        style.map("Secondary.TButton", background=[("active", "#cbd5e1"), ("disabled", "#f1f5f9")])
        
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", rowheight=36, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#f8fafc", foreground="#1e293b", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#eff6ff")], foreground=[("selected", "#1d4ed8")])
        style.configure("Horizontal.TProgressbar", background="#3b82f6", troughcolor="#e2e8f0", bordercolor="#e2e8f0")

    def _build_layout(self) -> None:
        self._build_header()

        main = ttk.Frame(self, style="App.TFrame", padding=22)
        main.pack(fill=tk.BOTH, expand=True)
        main.columnconfigure(0, weight=2)
        main.columnconfigure(1, weight=4)
        main.rowconfigure(1, weight=1)

        self._build_metrics(main)
        self._build_dataset_panel(main)
        self._build_results_panel(main)
        self._build_preview_panel(main)
        self._build_status_bar()

    def _build_header(self) -> None:
        header = ttk.Frame(self, style="Header.TFrame", padding=(28, 22))
        header.pack(fill=tk.X)

        title_block = ttk.Frame(header, style="Header.TFrame")
        title_block.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(title_block, text=APP_TITLE, style="HeaderTitle.TLabel").pack(anchor=tk.W)
        ttk.Label(
            title_block,
            text="Studi Komparasi Algoritma Kompresi Lossless (DEFLATE, BZip2, LZMA) pada Citra Digital.",
            style="HeaderSub.TLabel",
        ).pack(anchor=tk.W, pady=(5, 0))

        actions = ttk.Frame(header, style="Header.TFrame")
        actions.pack(side=tk.RIGHT)
        ttk.Button(actions, text="Pilih File", style="Secondary.TButton", command=self._pick_files).pack(side=tk.LEFT, padx=4)
        ttk.Button(actions, text="Pilih Folder", style="Secondary.TButton", command=self._pick_folder).pack(side=tk.LEFT, padx=4)
        self.compress_button = ttk.Button(actions, text="Compress", style="Primary.TButton", command=self._start_compression)
        self.compress_button.pack(side=tk.LEFT, padx=(12, 0))

    def _build_metrics(self, parent: ttk.Frame) -> None:
        metric_bar = ttk.Frame(parent, style="App.TFrame")
        metric_bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        metric_bar.columnconfigure((0, 1, 2), weight=1, uniform="metric")

        self.file_count_value = self._metric_card(metric_bar, "Selected JPEG", "0", 0)
        self.algorithm_count_value = self._metric_card(metric_bar, "Methods", str(len(ALGORITHMS)), 1)
        self.best_algorithm_value = self._metric_card(metric_bar, "Best Method", "-", 2)

    def _metric_card(self, parent: ttk.Frame, label: str, value: str, column: int) -> ttk.Label:
        frame = ttk.Frame(parent, style="Card.TFrame", padding=16)
        frame.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 10, 0))
        ttk.Label(frame, text=label, style="Muted.TLabel").pack(anchor=tk.W)
        value_label = ttk.Label(frame, text=value, style="Metric.TLabel")
        value_label.pack(anchor=tk.W, pady=(6, 0))
        return value_label

    def _build_dataset_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Card.TFrame", padding=16)
        panel.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        panel.rowconfigure(1, weight=1)
        panel.columnconfigure(0, weight=1)

        ttk.Label(panel, text="Input Dataset", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(panel, text="Gunakan satu jenis file: .jpg atau .jpeg.", style="Muted.TLabel").grid(row=0, column=1, sticky="e")

        self.file_list = tk.Listbox(
            panel,
            activestyle="none",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#dbe3ef",
            selectbackground="#dbeafe",
            selectforeground="#0f172a",
            bg="#ffffff",
            fg="#172033",
            font=("Segoe UI", 10),
        )
        self.file_list.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(14, 12))

        self.dataset_hint = ttk.Label(
            panel,
            text=f"Pilih minimal {MINIMUM_FILES} file JPEG/JPG untuk memulai komparasi.",
            style="Muted.TLabel",
        )
        self.dataset_hint.grid(row=2, column=0, columnspan=2, sticky="w")

    def _build_results_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Card.TFrame", padding=16)
        panel.grid(row=1, column=1, sticky="nsew")
        panel.rowconfigure(2, weight=1)
        panel.columnconfigure(0, weight=1)

        top = ttk.Frame(panel, style="Card.TFrame")
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.columnconfigure(0, weight=1)
        ttk.Label(top, text="Hasil Komparasi", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")

        self.method_summary = ttk.Frame(panel, style="Card.TFrame")
        self.method_summary.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(14, 12))
        self.method_summary.columnconfigure((0, 1, 2), weight=1, uniform="method")
        self._render_empty_method_cards()

        columns = ("file", "algorithm", "before", "after", "reduction", "time")
        self.result_table = ttk.Treeview(panel, columns=columns, show="headings")
        headings = {
            "file": "File",
            "algorithm": "Metode",
            "before": "Sebelum",
            "after": "Sesudah",
            "reduction": "Pengurangan",
            "time": "Waktu",
        }
        widths = {"file": 190, "algorithm": 130, "before": 95, "after": 95, "reduction": 110, "time": 85}
        for column in columns:
            self.result_table.heading(column, text=headings[column])
            self.result_table.column(column, width=widths[column], anchor=tk.W)

        scrollbar = ttk.Scrollbar(panel, orient=tk.VERTICAL, command=self.result_table.yview)
        self.result_table.configure(yscrollcommand=scrollbar.set)
        self.result_table.grid(row=2, column=0, sticky="nsew")
        scrollbar.grid(row=2, column=1, sticky="ns")
        self.result_table.bind("<<TreeviewSelect>>", self._on_result_selected)

    def _render_empty_method_cards(self) -> None:
        self._clear_method_cards()
        for index, algorithm in enumerate(ALGORITHMS):
            frame = ttk.Frame(self.method_summary, style="Card.TFrame", padding=(12, 10))
            frame.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0))
            ttk.Label(frame, text=algorithm.name, style="CardTitle.TLabel").pack(anchor=tk.W)
            ttk.Label(frame, text="Menunggu hasil kompresi", style="Muted.TLabel").pack(anchor=tk.W, pady=(4, 0))

    def _clear_method_cards(self) -> None:
        for child in self.method_summary.winfo_children():
            child.destroy()

    def _build_preview_panel(self, parent: ttk.Frame) -> None:
        panel = ttk.Frame(parent, style="Card.TFrame", padding=16)
        panel.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        panel.columnconfigure((0, 1), weight=1, uniform="preview")

        original = ttk.Frame(panel, style="Card.TFrame")
        original.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ttk.Label(original, text="Sebelum Kompresi", style="CardTitle.TLabel").pack(anchor=tk.W)
        self.original_meta = ttk.Label(original, text="Pilih baris hasil untuk melihat preview.", style="Muted.TLabel")
        self.original_meta.pack(anchor=tk.W, pady=(4, 10))
        
        self.original_preview = ttk.Label(original, background="#f8fafc", anchor=tk.CENTER)
        self.original_preview.pack(fill=tk.BOTH, expand=True)

        compressed = ttk.Frame(panel, style="Card.TFrame")
        compressed.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        header_frame = ttk.Frame(compressed, style="Card.TFrame")
        header_frame.pack(fill=tk.X)
        ttk.Label(header_frame, text="Sesudah Kompresi", style="CardTitle.TLabel").pack(side=tk.LEFT)
        
        self.compressed_meta = ttk.Label(compressed, text="Preview diambil dari hasil dekompresi lossless.", style="Muted.TLabel")
        self.compressed_meta.pack(anchor=tk.W, pady=(4, 10))
        
        self.visual_bar = tk.Canvas(compressed, height=12, bg="#e2e8f0", highlightthickness=0)
        self.visual_bar.pack(fill=tk.X, pady=(0, 10))
        
        self.compressed_preview = ttk.Label(compressed, background="#f8fafc", anchor=tk.CENTER)
        self.compressed_preview.pack(fill=tk.BOTH, expand=True)

    def _build_status_bar(self) -> None:
        status_frame = ttk.Frame(self, style="App.TFrame", padding=(22, 0, 22, 16))
        status_frame.pack(fill=tk.X)
        self.progress = ttk.Progressbar(status_frame, mode="indeterminate")
        self.progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 14))
        self.status_label = ttk.Label(status_frame, text="Ready", background="#f1f5f9", foreground="#475569")
        self.status_label.pack(side=tk.RIGHT)

    def _pick_files(self) -> None:
        paths = filedialog.askopenfilenames(
            title="Pilih minimal 10 file JPEG",
            filetypes=(("JPEG images", "*.jpg *.jpeg"), ("All files", "*.*")),
        )
        if paths:
            self._set_selected_files([Path(path) for path in paths])

    def _pick_folder(self) -> None:
        folder = filedialog.askdirectory(title="Pilih folder berisi file JPEG")
        if folder:
            files = self.service.collect_images_from_folder(Path(folder))
            self._set_selected_files(files)

    def _set_selected_files(self, files: list[Path]) -> None:
        self.selected_files = sorted(set(files))
        self.file_list.delete(0, tk.END)
        for path in self.selected_files:
            self.file_list.insert(tk.END, f"{path.name}  -  {format_bytes(path.stat().st_size)}")

        self._clear_results()
        count = len(self.selected_files)
        self.file_count_value.configure(text=str(count))
        if count < MINIMUM_FILES:
            self.dataset_hint.configure(text=f"Masih kurang {MINIMUM_FILES - count} file JPEG.")
            self.compress_button.state(["disabled"])
        else:
            self.dataset_hint.configure(text="Dataset siap. Klik Compress untuk membandingkan 3 metode.")
            self.compress_button.state(["!disabled"])

    def _start_compression(self) -> None:
        if len(self.selected_files) < MINIMUM_FILES:
            messagebox.showwarning("Dataset belum cukup", f"Pilih minimal {MINIMUM_FILES} file JPEG/JPG.")
            return

        self.compress_button.state(["disabled"])
        self.progress.start(12)
        self.status_label.configure(text="Compressing...")
        self._clear_results()

        worker = threading.Thread(target=self._run_compression_worker, daemon=True)
        worker.start()

    def _run_compression_worker(self) -> None:
        try:
            results = self.service.compress_dataset(self.selected_files)
        except Exception as exc:
            self.after(0, self._compression_failed, exc)
            return
        self.after(0, self._compression_finished, results)

    def _compression_finished(self, results: list[CompressionResult]) -> None:
        self.progress.stop()
        self.compress_button.state(["!disabled"])
        self.results = results
        self._populate_results(results)
        self._update_summary(results)
        self.status_label.configure(text=f"Selesai. {len(results)} hasil kompresi dihitung.")

    def _compression_failed(self, exc: Exception) -> None:
        self.progress.stop()
        self.compress_button.state(["!disabled"])
        self.status_label.configure(text="Failed")
        messagebox.showerror("Kompresi gagal", str(exc))

    def _clear_results(self) -> None:
        for item in self.result_table.get_children():
            self.result_table.delete(item)
        self.result_by_item.clear()
        self.results = []
        self.best_algorithm_value.configure(text="-")
        self.visual_bar.delete("all")
        self._render_empty_method_cards()

    def _populate_results(self, results: list[CompressionResult]) -> None:
        for result in results:
            item_id = self.result_table.insert(
                "",
                tk.END,
                values=(
                    result.image_path.name,
                    result.algorithm_name,
                    format_bytes(result.original_size),
                    format_bytes(result.compressed_size),
                    f"{result.reduction_percent:.2f}%",
                    f"{result.elapsed_ms:.1f} ms",
                ),
            )
            self.result_by_item[item_id] = result

        first_item = self.result_table.get_children()
        if first_item:
            self.result_table.selection_set(first_item[0])

    def _update_summary(self, results: list[CompressionResult]) -> None:
        if not results:
            return

        summaries = []
        for algorithm in ALGORITHMS:
            algorithm_results = [result for result in results if result.algorithm_name == algorithm.name]
            total_original = sum(result.original_size for result in algorithm_results)
            total_compressed = sum(result.compressed_size for result in algorithm_results)
            average_reduction = sum(result.reduction_percent for result in algorithm_results) / len(algorithm_results)
            summaries.append(
                {
                    "name": algorithm.name,
                    "average_reduction": average_reduction,
                    "total_original": total_original,
                    "total_compressed": total_compressed,
                    "average_time": sum(result.elapsed_ms for result in algorithm_results) / len(algorithm_results),
                }
            )

        best = max(summaries, key=lambda item: item["average_reduction"])
        self.best_algorithm_value.configure(text=f"{best['name']} ({best['average_reduction']:.2f}%)")
        self._render_method_summary(summaries, best["name"])

    def _render_method_summary(self, summaries: list[dict[str, float | str]], best_name: str) -> None:
        self._clear_method_cards()
        sorted_summaries = sorted(summaries, key=lambda item: float(item["average_reduction"]), reverse=True)
        for index, summary in enumerate(sorted_summaries):
            frame = ttk.Frame(self.method_summary, style="Card.TFrame", padding=(12, 10))
            frame.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0))
            title_style = "Best.TLabel" if summary["name"] == best_name else "CardTitle.TLabel"
            title = f"#{index + 1} {summary['name']}"
            ttk.Label(frame, text=title, style=title_style).pack(anchor=tk.W)
            ttk.Label(
                frame,
                text=f"Avg reduction: {float(summary['average_reduction']):.2f}%",
                style="Body.TLabel",
            ).pack(anchor=tk.W, pady=(5, 0))
            ttk.Label(
                frame,
                text=f"Total: {format_bytes(int(summary['total_original']))} -> {format_bytes(int(summary['total_compressed']))}",
                style="Muted.TLabel",
            ).pack(anchor=tk.W, pady=(3, 0))
            ttk.Label(
                frame,
                text=f"Avg time: {float(summary['average_time']):.1f} ms",
                style="Muted.TLabel",
            ).pack(anchor=tk.W, pady=(3, 0))

    def _on_result_selected(self, _event: tk.Event) -> None:
        selection = self.result_table.selection()
        if not selection:
            return

        result = self.result_by_item.get(selection[0])
        if result is None:
            return

        self._show_preview(result)

    def _show_preview(self, result: CompressionResult) -> None:
        self.original_photo = self._make_preview(result.image_path)
        self.compressed_photo = self._make_preview(result.preview_path)
        self.original_preview.configure(image=self.original_photo)
        self.compressed_preview.configure(image=self.compressed_photo)
        self.original_meta.configure(text=f"{result.image_path.name} - {format_bytes(result.original_size)}")
        self.compressed_meta.configure(
            text=f"{result.algorithm_name} - {format_bytes(result.compressed_size)} - Pengurangan {result.reduction_percent:.2f}%"
        )
        self._draw_visual_bar(result)

    def _draw_visual_bar(self, result: CompressionResult) -> None:
        self.visual_bar.delete("all")
        width = self.visual_bar.winfo_width()
        if width <= 1:
            width = 400
            
        if result.original_size <= 0:
            return
            
        ratio = result.compressed_size / result.original_size
        compressed_width = int(width * ratio)
        
        # Draw background (original size)
        self.visual_bar.create_rectangle(0, 0, width, 12, fill="#e2e8f0", outline="")
        # Draw foreground (compressed size)
        self.visual_bar.create_rectangle(0, 0, compressed_width, 12, fill="#059669" if ratio < 1 else "#ef4444", outline="")

    @staticmethod
    def _make_preview(path: Path, size: tuple[int, int] = (500, 230)) -> ImageTk.PhotoImage:
        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail(size, Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", size, "#f8fafc")
            x = (size[0] - image.width) // 2
            y = (size[1] - image.height) // 2
            canvas.paste(image, (x, y))
        return ImageTk.PhotoImage(canvas)


def main() -> None:
    app = CompressionStudyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
