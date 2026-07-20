# Validator Digit Kontrol ISBN-13 — Simulasi DFA

Proyek UAS mata kuliah **Teori Bahasa dan Otomata**.

## Deskripsi studi kasus

Setiap buku yang diterbitkan memiliki nomor **ISBN-13**, yaitu kode identitas
13 digit yang di dalamnya terdapat satu **digit kontrol (check digit)**.
Digit ini dihitung dari 12 digit sebelumnya menggunakan rumus checksum
standar internasional (ISBN-13/EAN-13). Proyek ini membangun aplikasi web
yang memvalidasi apakah sebuah nomor ISBN-13 valid berdasarkan checksum
tersebut, dengan data uji diambil dari dataset buku publik di Kaggle
(`books.csv`, ±31.000 judul buku).

## Jenis otomata yang diimplementasikan

**Deterministic Finite Automata (DFA)**

- **Alfabet (Σ):** `{0, 1, 2, ..., 9}`
- **State:** pasangan `(posisi, sisa_bagi_mod_10)` — tetap berjumlah
  terhingga, sehingga mesin ini murni DFA (bukan otomata bermemori tak
  terbatas).
- **Fungsi transisi:** setiap digit dikalikan bobot berselang-seling
  `1, 3, 1, 3, ...` sesuai posisinya, lalu ditambahkan ke sisa bagi
  berjalan modulo 10.
- **State awal:** `q0`, sisa bagi = 0.
- **State accept:** setelah 13 digit terbaca, sisa bagi berjalan = 0.
- **State reject:** karakter bukan digit, panjang ≠ 13, atau sisa bagi
  akhir ≠ 0.

Diagram state:

```
q0 --digit ganjil (×1)--> q(ganjil) --digit genap (×3)--> q(genap)
   ...berulang hingga digit ke-13...
                          |
                          v
        sisa mod 10 = 0 ?  --ya--> ACCEPT
                          --tidak-> REJECT
```

Implementasi lengkap ada di [`dfa.py`](dfa.py).

## Struktur folder

```
isbn-dfa-validator/
├── app.py                  # Entry point Flask, routing halaman & API
├── dfa.py                  # Implementasi murni DFA (terpisah dari Flask)
├── requirements.txt        # Dependensi Python
├── .gitignore
├── README.md
├── data/
│   └── sample_isbn.json    # Sampel ISBN dari dataset Kaggle (valid & tidak valid)
├── templates/
│   └── index.html          # Halaman utama (Jinja2)
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── main.js         # Memanggil API /api/validate, render jejak state DFA
```

## Cara menjalankan secara lokal

```bash
# 1. Clone repository
git clone <url-repo-anda>
cd isbn-dfa-validator

# 2. Buat virtual environment (opsional tapi disarankan)
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
python app.py

# 5. Buka di browser
# http://localhost:5000
```

Uji cepat DFA langsung dari terminal tanpa server:

```bash
python dfa.py 9788417347000
```

## Dataset

Dataset asli (`books.csv`) diunduh dari Kaggle:
[Books with ISBN of different genres](https://www.kaggle.com/datasets/danielalbarracinm/books-with-isbn-of-different-genres).
Berkas `data/sample_isbn.json` berisi sampel kurasi (20 ISBN valid + 18 ISBN
yang gagal checksum dari dataset asli) yang digunakan sebagai data uji
langsung di aplikasi.

## Tautan

- Aplikasi live (.my.id): `TODO — isi setelah deploy`
- Video presentasi (YouTube): `TODO — isi setelah upload`

## Deploy ke domain .my.id

Aplikasi ini adalah aplikasi Flask standar sehingga bisa di-deploy dengan
WSGI server seperti `gunicorn` di belakang reverse proxy (Nginx), misalnya
di VPS atau shared hosting yang mendukung Python:

```bash
gunicorn -w 2 -b 0.0.0.0:8000 app:app
```

Arahkan domain `.my.id` Anda ke server tersebut melalui DNS A record,
lalu konfigurasikan Nginx sebagai reverse proxy ke port `8000`.
