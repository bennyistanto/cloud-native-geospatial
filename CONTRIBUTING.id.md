# Berkontribusi

Terima kasih atas bantuan Anda. Koreksi, bab baru, dan terjemahan sangat diterima, dalam bahasa Indonesia
atau bahasa Inggris. English: [CONTRIBUTING.md](CONTRIBUTING.md).

Untuk perbaikan kecil (salah ketik, tautan rusak), sunting file langsung di GitHub dan buka pull request.
Untuk perubahan yang lebih besar, buka issue terlebih dahulu agar pekerjaan yang sama tidak dikerjakan dua kali.

## Persiapan

```bash
git clone https://github.com/osgeoid/cloud-native-geospatial.git
cd cloud-native-geospatial
conda env create -f environment.yml
conda activate cloud-native-geospatial
python tools/site.py preview
```

Anda juga memerlukan [Quarto](https://quarto.org/docs/get-started/) 1.11 atau lebih baru di PATH. `preview`
membuka situs di peramban dan memuatnya ulang setiap kali Anda menyimpan file.

## Menulis atau mengubah sebuah bab

- Mulai bab baru dengan `python tools/new_chapter.py NN nama "Judul" --lang id` (tanpa `--lang id` untuk
  bahasa Inggris, `--qmd` untuk halaman tanpa kode). Bab itu ditambahkan ke `tutorial.yml`; sunting
  `summary`-nya di sana.
- Ikuti susunan dan gaya penulisan bab yang sudah ada, misalnya Bab 6: front matter dengan `glance`, tujuan
  pembelajaran, bagian bernomor, "Lihat dulu sebelum lanjut" setelah keluaran, titik periksa di akhir,
  pemecahan masalah, dan bagian berikutnya.
- **Pakai judul yang lugas.** Judul tutorial, bab, bagian, peta, dan grafik menyebutkan topik atau metodenya:
  "Klasifikasi bentuk lahan", bukan "Wajah-wajah bumi". Jangan memakai judul puitis, metafora, atau permainan kata.
  Nama file mengikuti judulnya.
- **Ukur atau kutip.** Setiap angka dan fakta berasal dari keluaran sel di bab yang sama atau dari baris
  `ledger.md`, dirujuk dalam teks sebagai "ledger L1". Tambahkan barisnya dulu, baru kalimatnya.
- Beri setiap gambar teks alternatif: baris `#| fig-alt: "..."` di awal sel yang menggambarnya.
- Ilustrasi digambar oleh `python figures/illustrations.py`, dalam bahasa Inggris dan bahasa Indonesia. Masing-masing adalah satu fungsi di
  `figures/drawings/`; sebuah bab menampilkannya dengan `![keterangan](../assets/illustrations/<nama>.id.svg){fig-alt="..."}`.
- Sebelum melakukan commit notebook, mulai ulang kernel dan jalankan semua sel, agar keluaran yang
  tersimpan lengkap dan berurutan. Jangan masukkan data ke repositori, kecuali file kecil di `sample-data/`.

## Menerjemahkan sebuah bab

Bab berbahasa Indonesia dibangun dari file teks biasa di `i18n/id/`, di samping teks bahasa Inggrisnya di `i18n/en/`.
[`i18n/README.md`](i18n/README.md) menjelaskan file-file itu, dan [`i18n/glossary.md`](i18n/glossary.md) memuat istilah
yang disepakati.

1. `python tools/translations.py` menampilkan setiap bab dan status terjemahannya: current (mutakhir), stale (usang),
   unstamped (belum di-stamp), atau missing (belum ada).
2. Ubah teks bahasa Indonesia di `i18n/id/chNN.yml`, atau tulis file itu untuk bab yang belum memilikinya. Jangan
   menyunting notebook di `id/`.
3. `python tools/i18n.py build NN` menulis notebook `id/NN-nama.ipynb` dan mencatat versi bahasa Inggris yang
   diterjemahkan. Perintah ini berhenti dan menyebutkan blok teks yang bahasa Inggrisnya sudah berubah.

## Sebelum membuka pull request

```bash
python tools/site.py render
```

Perintah ini menyiapkan halaman yang dibuat otomatis, memeriksa ukuran notebook, merender situs, dan
memeriksanya. Hasil akhirnya harus `check_site: ok`. Pemeriksaan yang sama berjalan di GitHub untuk setiap
pull request.

## File yang tidak perlu Anda sunting

`tools/prepare.py` menulis file-file berikut sebelum setiap render, dan file-file itu tidak di-commit:
`_nav.yml`, `_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`. Sunting `tutorial.yml` dan `ledger.md` saja.
