# Ai-Harumanis on Google Play: text to paste

Written for version 1.12.0 (22). Set Bahasa Malaysia (ms-MY) as the default language, then add English (en-GB) as a translation.

Selling through Beli Harumanis is left out of the description because the marketplace is paused and those buttons say "Akan datang" in the app.

## Bahasa Malaysia

### App name

```name
Ai-Harumanis: Urus Ladang
```

### Short description

```short
Ukur buah Harumanis dengan kamera, anggar tarikh tuai dan urus pokok anda.
```

### Full description

```full
Ai-Harumanis membantu pekebun mangga Harumanis merekod pokok, mengukur buah di atas pokok dan menganggar tarikh tuai dengan kamera telefon.

UKUR BUAH DENGAN KAMERA
Halakan kamera pada sebiji mangga. Letakkan pelekat rujukan pada atau di sebelah buah, atau buka tapak tangan anda di sebelahnya, kemudian tekan Tangkap. Aplikasi mengira saiz buah dalam sentimeter dan memberitahu sama ada buah itu sedia untuk dibungkus.

ANGGAR TARIKH TUAI
Setiap buah yang direkod mendapat label sendiri, contohnya T01-001, bersama peringkat dan anggaran hari sebelum tuai. Anda boleh menanda buah yang sudah dituai atau gugur, dan memilih warna tag yang sama dengan warna pada kertas pembungkus.

PETA LADANG
Tambah pokok bersama kedudukan GPS dan lihat semuanya di peta satelit. Papan pemuka menunjukkan jumlah pokok, buah aktif, buah dituai dan buah gugur bagi musim semasa.

SEMAK KEMATANGAN ISI
Belah mangga dan ambil gambar isinya. Aplikasi membandingkan warna isi dengan rujukan Nasir et al. (2021) dan memberi anggaran Brix, kepejalan dan baki hari sebelum masak pada suhu bilik.

PENGUMUMAN DAN PERINGATAN
Terima notis kursus dan bengkel untuk pekebun, serta peringatan apabila buah hampir sedia dituai.

BAHASA
Bahasa Malaysia dan Inggeris.

SEBELUM ANDA MULA
• Akaun percuma dan sambungan internet diperlukan.
• Saiz, tarikh tuai dan Brix ialah anggaran. Periksa buah sendiri sebelum menuai.
• Gambar imbasan dianalisis di pelayan kami dan tidak disimpan.
• Ai-Harumanis dikendalikan oleh unitani.com. Ia bukan aplikasi rasmi kerajaan dan tidak mewakili mana-mana agensi kerajaan. Pengumuman Jabatan Pertanian Perlis dihantar melalui akaun jabatan itu dalam aplikasi.

Soalan atau masalah: admin@unitani.com
```

### Release notes

```notes
Keluaran pertama di Google Play.
• Padam akaun terus dari skrin Profil.
• Dasar privasi dalam Bahasa Malaysia dan Inggeris.
• Aplikasi tidak lagi meminta akses kepada mikrofon atau semua gambar anda.
```

## English

### App name

```name
Ai-Harumanis: Farm Manager
```

### Short description

```short
Measure Harumanis mangoes by camera, estimate harvest dates, manage your trees.
```

### Full description

```full
Ai-Harumanis helps Harumanis mango growers record their trees, measure fruit on the tree and estimate harvest dates with a phone camera.

MEASURE FRUIT WITH THE CAMERA
Point the camera at one mango. Place the reference sticker on or beside the fruit, or hold your open palm beside it, then tap Capture. The app works out the fruit size in centimetres and tells you whether it is ready for bagging.

ESTIMATE THE HARVEST DATE
Each recorded fruit gets its own label, such as T01-001, with its stage and the estimated days to harvest. You can mark fruit as harvested or fallen, and pick the tag colour that matches your bagging paper.

FARM MAP
Add trees with their GPS position and see them all on a satellite map. The dashboard shows the number of trees and the active, harvested and fallen fruit for the current season.

CHECK PULP RIPENESS
Cut a mango in half and photograph the pulp. The app compares its colour with the reference in Nasir et al. (2021) and estimates Brix, firmness and the days left to ripen at room temperature.

ANNOUNCEMENTS AND REMINDERS
Get notices about courses and workshops for growers, and a reminder when fruit is close to harvest.

LANGUAGES
Bahasa Malaysia and English.

BEFORE YOU START
• You need a free account and an internet connection.
• Size, harvest date and Brix are estimates. Check the fruit yourself before you harvest.
• Scan photos are analysed on our server and not stored.
• Ai-Harumanis is run by unitani.com. It is not an official government app and does not represent any government agency. Announcements from the Department of Agriculture Perlis are posted through the department's own account in the app.

Questions or problems: admin@unitani.com
```

### Release notes

```notes
First release on Google Play.
• Delete your account from the Profile screen.
• Privacy policy in Bahasa Malaysia and English.
• The app no longer asks for the microphone or for all your photos.
```

## Store settings

| Field | Value |
|---|---|
| App or game | App |
| Free or paid | Free |
| Category | Productivity |
| Email | admin@unitani.com |
| Website | https://mlharum.unitani.com |
| Privacy policy | https://mlharum.unitani.com/privacy |

## Images

Ready, in `docs/play-store/images/` (PNG files are gitignored, so they are only on this computer):

- Icon: `icon-512.png`
- Feature graphic: `feature-graphic-ms.png` for Bahasa Malaysia, `feature-graphic-en.png` for English
- Phone screenshots: `screenshot-ms-1` to `3` and `screenshot-en-1` to `3`, taken from 1.12.0 with the demo farm

Worth adding later: a real scan result and a pulp result, which need a mango in front of the camera. Retake the map screenshot once the zoom buttons and the Google logo no longer sit behind the phone's navigation buttons.

The demo login for Google's reviewers is not in this repo. Refresh the account after 1 January with `mlharum-api/scripts/seed_demo_account.py`.
