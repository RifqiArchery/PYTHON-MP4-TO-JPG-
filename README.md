# MP4 to JPG

Aplikasi desktop sederhana untuk mengekstrak video MP4 menjadi gambar JPG. Semua proses berjalan lokal di komputer, video tidak diunggah ke mana pun.

## Fitur

- Interval pengambilan gambar bisa diatur, dari satu gambar per beberapa detik sampai semua frame
- Preset siap pakai: 1, 2, 5, 10 gambar/detik, dan semua frame
- Progress bar dan jumlah gambar yang sudah tersimpan
- Proses bisa dihentikan kapan saja, gambar yang sudah tersimpan tidak hilang
- Hasil disimpan dengan kualitas JPG 95

## Requirement

- Windows 10/11
- Python 3.8 atau lebih baru (diuji dengan Python 3.12)
- Tkinter (sudah termasuk di installer Python untuk Windows)
- `opencv-python` 4.8.0 atau lebih baru

## Instalasi

Unduh lewat **Code > Download ZIP** lalu ekstrak, atau clone repository ini. Buka CMD di folder aplikasi, lalu jalankan:

```bash
py -m pip install -r requirements.txt
```

## Cara menggunakan

1. Jalankan aplikasi:

   ```bash
   py mp4_to_jpg.py
   ```

2. Pilih preset atau isi interval secara manual.
3. Klik **Buka File** dan pilih video.
4. Klik **Start**. Klik **Stop** kalau ingin berhenti di tengah proses.
5. Setelah selesai, folder hasil terbuka otomatis.

## Interval

| Interval (detik) | Hasil |
| --- | --- |
| `5` | 1 gambar setiap 5 detik |
| `1` | 1 gambar/detik |
| `0.5` | 2 gambar/detik |
| `0.2` | 5 gambar/detik |
| `0.1` | 10 gambar/detik |
| `0` | Semua frame |

Interval dibulatkan ke frame terdekat, jadi jumlah gambar bisa sedikit berbeda tergantung FPS video.

## Lokasi hasil

Gambar disimpan di folder baru di sebelah file video:

```text
video.mp4
video_JPG/
  frame_000001.jpg
  frame_000002.jpg
  ...
```

Memproses video yang sama lagi akan menimpa gambar lama dengan nama yang sama. Hapus atau pindahkan folder hasil lama dulu kalau intervalnya diubah.

## Kendala umum

| Pesan | Solusi |
| --- | --- |
| Library belum tersedia | Jalankan `py -m pip install -r requirements.txt` |
| Video tidak dapat dibuka | File rusak atau codec tidak didukung, coba konversi ulang ke MP4 H.264 |
| Gagal menyimpan salah satu frame JPG | Pastikan disk tidak penuh dan folder bisa ditulis. Hindari karakter non-Latin atau emoji di nama file dan folder |

Mode semua frame bisa menghasilkan ribuan gambar. Video 30 FPS berdurasi 1 menit menghasilkan sekitar 1.800 file.
