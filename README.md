# Tangkap Pisang

Game arcade 2D berbasis Python dan Pygame yang berjalan pada 60 FPS (`600x500` piksel). Pemain menggerakkan monyet dengan keranjang kayu di bagian bawah layar untuk menangkap pisang dan item pendukung sambil menghindari bom.

## Fitur Utama

- **Latar dan Grafis Prosedural**: Latar langit senja, bukit bertumpuk, pepohonan, semak, karakter monyet, keranjang anyaman kayu, efek bayangan tipis, serta seluruh item digambar langsung dengan Pygame tanpa aset gambar eksternal.
- **Efek Suara Prosedural**: Audio dibuat langsung menggunakan `pygame.mixer` untuk tangkapan pisang, pisang emas, item hati, aktivasi dan tangkisan *shield*, ledakan bom, serta *game over*, tanpa file audio eksternal.
- **Kontrol Audio (Mute)**: Suara dapat dibisukan atau diaktifkan kembali lewat tombol `M` atau klik ikon speaker di sudut kanan atas layar.
- **Kesulitan Bertahap**: Kecepatan jatuh item bertambah sesuai skor (`SPEED_BOOST = 0.08`, batas atas `SPEED_MAX = 11.0`), jeda kemunculan item makin singkat, dan notifikasi `Makin cepat!` tampil tiap kelipatan 10 skor.
- **Penyimpanan Skor Tertinggi**: Rekor skor otomatis disimpan secara lokal ke `high_score.json`.
- **State Permainan**: Mendukung kondisi `playing`, `paused`, dan `game_over` dengan opsi ulang instan (`R`).

## Jenis Item dan Efek

| Item | Peluang Muncul | Efek Saat Tertangkap |
| :--- | :---: | :--- |
| **Pisang** (`Banana`) | 51% | Menambah `+1` skor. |
| **Pisang Emas** (`GoldenBanana`) | 12% | Menambah `+2` skor dan menampilkan pesan `+2 PISANG EMAS!`. |
| **Hati** (`Heart`) | 6% | Menambah `+1` nyawa hingga batas maksimal 5. Jika nyawa sudah penuh, memberi bonus `+1` skor (`NYAWA FULL! (+1 Skor)`). |
| **Shield** (`Shield`) | 7% | Mengaktifkan perisai pelindung selama 5 detik (`300` frame) untuk menahan bom (`SHIELD AKTIF!`). |
| **Bom** (`Bomb`) | 24% | Mengurangi `1` nyawa. Jika perisai sedang aktif, bom ditahan tanpa mengurangi nyawa (`BOM DITAHAN SHIELD!`). |

## Kontrol Permainan

| Input | Aksi |
| :--- | :--- |
| `Panah Kiri` / `A` | Geser keranjang ke kiri |
| `Panah Kanan` / `D` | Geser keranjang ke kanan |
| `P` | Jeda (*Pause*) / lanjutkan permainan |
| `R` | Mulai ulang permainan dari awal |
| `M` atau klik ikon speaker | Matikan / nyalakan efek suara (*Mute*) |
| `ESC` | Keluar dari game |

## Struktur Folder

```text
Personal/tangkep_pisang/
├── main.py              # Entry point utama (inisialisasi Pygame dan menjalankan Game)
├── config.py            # Konstanta layar, FPS, kecepatan, probabilitas spawn, nyawa, dan palet warna
├── game.py              # Game loop, manajemen state, spawner dinamis, notifikasi, dan high_score.json
├── renderer.py          # Pre-rendered background hutan, bayangan, karakter, item, HUD, Pause, dan Game Over
├── sound.py             # Generator efek suara prosedural (pygame.mixer) dan kontrol mute
├── entities/
│   ├── __init__.py      # Ekspor kelas entitas
│   ├── basket.py        # Logika gerak pemain, batas layar, dan timer shield
│   └── items.py         # Kelas dasar FallingItem serta subclass Banana, GoldenBanana, Heart, Shield, Bomb
├── requirements.txt     # Daftar dependensi Python
├── .gitignore           # Mengabaikan cache Python, .venv, dan high_score.json
└── README.md            # Dokumentasi proyek
```

## Cara Menjalankan

1. Pastikan Python 3.10+ sudah terpasang, lalu masuk ke folder proyek:
   ```powershell
   cd "Personal/tangkep_pisang"
   ```
2. Pasang dependensi Pygame:
   ```powershell
   pip install -r requirements.txt
   ```
3. Jalankan game:
   ```powershell
   python main.py
   ```
