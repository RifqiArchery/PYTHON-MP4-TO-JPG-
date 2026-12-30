import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

try:
    import cv2
except ImportError:
    cv2 = None


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4 to JPG - Local")
        # Larger window so Start/Stop remain visible, including on scaled Windows displays.
        self.root.geometry("680x560")
        self.root.minsize(640, 520)
        self.root.resizable(True, True)

        self.video_path = tk.StringVar()
        self.interval = tk.StringVar(value="1")
        self.preset = tk.StringVar(value="1 gambar/detik")
        self.status = tk.StringVar(value="Atur interval, pilih video, lalu tekan Start.")
        self.detail = tk.StringVar(value="Belum ada video dipilih.")
        self.progress = tk.DoubleVar(value=0)

        self.worker = None
        self.stop_event = threading.Event()
        self.running = False

        main = ttk.Frame(root, padding=20)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="MP4 to JPG", font=("Segoe UI", 19, "bold")).pack(anchor="w")
        ttk.Label(
            main,
            text="Ekstrak video menjadi gambar JPG secara lokal.",
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(3, 18))

        settings = ttk.LabelFrame(main, text="Pengaturan interval", padding=14)
        settings.pack(fill="x", pady=(0, 14))

        ttk.Label(settings, text="Ambil gambar setiap:").grid(row=0, column=0, sticky="w")
        self.interval_entry = ttk.Entry(settings, textvariable=self.interval, width=12)
        self.interval_entry.grid(row=0, column=1, padx=(10, 7), sticky="w")
        ttk.Label(settings, text="detik").grid(row=0, column=2, sticky="w")

        ttk.Label(settings, text="Preset:").grid(row=1, column=0, sticky="w", pady=(12, 0))
        self.preset_box = ttk.Combobox(
            settings, textvariable=self.preset,
            values=[
                "1 gambar/detik", "2 gambar/detik", "5 gambar/detik",
                "10 gambar/detik", "Semua frame (FPS penuh)", "Manual"
            ],
            state="readonly", width=27
        )
        self.preset_box.grid(row=1, column=1, columnspan=2, padx=(10, 0), pady=(12, 0), sticky="w")
        self.preset_box.bind("<<ComboboxSelected>>", self.apply_preset)

        ttk.Label(
            settings,
            text="Contoh: 0.5 = 2 gambar/detik | 0.1 = 10 gambar/detik | 0 = semua frame.",
            foreground="#555555"
        ).grid(row=2, column=0, columnspan=3, sticky="w", pady=(10, 0))

        file_frame = ttk.LabelFrame(main, text="File video", padding=14)
        file_frame.pack(fill="x", pady=(0, 16))
        self.path_entry = ttk.Entry(file_frame, textvariable=self.video_path, state="readonly")
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.browse_button = ttk.Button(file_frame, text="Buka File", command=self.browse_file)
        self.browse_button.pack(side="right")

        ttk.Label(main, textvariable=self.status, wraplength=610).pack(anchor="w", pady=(0, 10))
        self.progress_bar = ttk.Progressbar(main, variable=self.progress, maximum=100)
        self.progress_bar.pack(fill="x", pady=(0, 7))
        ttk.Label(main, textvariable=self.detail, wraplength=610).pack(anchor="w")

        # Dedicated bottom control row; it stays visible as the window resizes.
        controls = ttk.Frame(main)
        controls.pack(side="bottom", fill="x", pady=(24, 0))
        self.stop_button = ttk.Button(controls, text="Stop", command=self.stop_conversion, state="disabled")
        self.stop_button.pack(side="right", padx=(10, 0))
        self.start_button = ttk.Button(controls, text="Start", command=self.start_conversion)
        self.start_button.pack(side="right")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def apply_preset(self, _event=None):
        values = {
            "1 gambar/detik": "1",
            "2 gambar/detik": "0.5",
            "5 gambar/detik": "0.2",
            "10 gambar/detik": "0.1",
            "Semua frame (FPS penuh)": "0"
        }
        selected = self.preset.get()
        if selected in values:
            self.interval.set(values[selected])

    def browse_file(self):
        path = filedialog.askopenfilename(
            title="Pilih video",
            filetypes=[("Video MP4", "*.mp4"), ("Semua file", "*.*")]
        )
        if path:
            self.video_path.set(path)
            self.status.set("Video siap. Periksa interval, lalu tekan Start.")
            self.detail.set(f"File: {Path(path).name}")
            self.progress.set(0)

    def start_conversion(self):
        if self.running:
            return
        path = self.video_path.get().strip()
        if not path or not Path(path).is_file():
            messagebox.showwarning("Video belum dipilih", "Tekan Buka File dan pilih video MP4 terlebih dahulu.")
            return
        try:
            interval = float(self.interval.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror("Interval tidak valid", "Masukkan angka seperti 1, 0.5, 0.1, atau 0.")
            return
        if interval < 0:
            messagebox.showerror("Interval tidak valid", "Interval tidak boleh kurang dari 0.")
            return

        self.stop_event.clear()
        self.running = True
        self.progress.set(0)
        self.status.set("Memulai proses...")
        output_dir = Path(path).parent / f"{Path(path).stem}_JPG"

        self.start_button.configure(state="disabled")
        self.browse_button.configure(state="disabled")
        self.interval_entry.configure(state="disabled")
        self.preset_box.configure(state="disabled")
        self.stop_button.configure(state="normal")

        self.worker = threading.Thread(
            target=self.extract_frames, args=(path, output_dir, interval), daemon=True
        )
        self.worker.start()

    def extract_frames(self, video_path, output_dir, interval):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            self.root.after(0, self.finish, False, "Video tidak dapat dibuka.", output_dir, 0)
            return
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not fps or fps <= 0:
            cap.release()
            self.root.after(0, self.finish, False, "Informasi FPS video tidak valid.", output_dir, 0)
            return

        frame_step = 1 if interval == 0 else max(1, round(fps * interval))
        output_dir.mkdir(parents=True, exist_ok=True)
        saved = 0
        frame_index = 0
        error = None

        while not self.stop_event.is_set():
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % frame_step == 0:
                filename = output_dir / f"frame_{saved + 1:06d}.jpg"
                if not cv2.imwrite(str(filename), frame, [cv2.IMWRITE_JPEG_QUALITY, 95]):
                    error = "Gagal menyimpan salah satu frame JPG."
                    break
                saved += 1
            frame_index += 1
            if frame_index % max(1, int(fps)) == 0 or frame_index == total_frames:
                percent = (frame_index / total_frames * 100) if total_frames else 0
                self.root.after(0, self.update_progress, percent, saved, frame_index, total_frames)

        cap.release()
        if error:
            ok, message = False, error
        elif self.stop_event.is_set():
            ok, message = True, f"Proses dihentikan. {saved} gambar JPG sudah tersimpan."
        else:
            ok, message = True, f"Selesai! {saved} gambar JPG berhasil disimpan."
        self.root.after(0, self.finish, ok, message, output_dir, saved)

    def update_progress(self, percent, saved, current, total):
        self.progress.set(percent)
        self.detail.set(f"Progress: {percent:.1f}% | Frame: {current}/{total} | JPG tersimpan: {saved}")

    def finish(self, ok, message, output_dir, saved):
        self.running = False
        self.start_button.configure(state="normal")
        self.browse_button.configure(state="normal")
        self.interval_entry.configure(state="normal")
        self.preset_box.configure(state="readonly")
        self.stop_button.configure(state="disabled")
        self.status.set(message)
        self.detail.set(f"Folder hasil: {output_dir} | JPG tersimpan: {saved}")
        if ok and saved > 0:
            messagebox.showinfo("Proses selesai", f"{message}\n\nHasil:\n{output_dir}")
            if os.name == "nt":
                try:
                    os.startfile(str(output_dir))
                except Exception:
                    pass
        elif not ok:
            messagebox.showerror("Proses gagal", message)

    def stop_conversion(self):
        if self.running:
            self.stop_event.set()
            self.status.set("Menghentikan proses... tunggu sebentar.")
            self.stop_button.configure(state="disabled")

    def on_close(self):
        if self.running:
            if messagebox.askyesno("Keluar", "Proses sedang berjalan. Hentikan dan keluar?"):
                self.stop_event.set()
                self.root.after(250, self.check_worker_before_close)
        else:
            self.root.destroy()

    def check_worker_before_close(self):
        if self.worker and self.worker.is_alive():
            self.root.after(250, self.check_worker_before_close)
        else:
            self.root.destroy()


if __name__ == "__main__":
    if cv2 is None:
        temp = tk.Tk()
        temp.withdraw()
        messagebox.showerror("Library belum tersedia", "OpenCV belum terpasang.\nJalankan: py -m pip install -r requirements.txt")
        raise SystemExit(1)
    root = tk.Tk()
    App(root)
    root.mainloop()
