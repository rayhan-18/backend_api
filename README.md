# Notification API + Web Admin (Python Flask + MySQL)

Backend untuk **Materi 8 (API Fundamental)**, **Materi 9 (Flutter + API)**, **Pertemuan 12 (Chat)**, dan **Pertemuan 13 (Pelacak Lari)**.
Satu aplikasi Flask yang melayani dua client:

```
 Web Admin (browser) ──fetch + X-API-Key──────────┐
                                                  ▼
                                         Flask  /api/...  ──► MySQL (kampus_notif)
                                                  ▲       └─► FCM ──► HP
 Aplikasi Flutter ──http + Bearer Firebase ID token┘
```

## Struktur

```
backend_api/
├── app.py              ← titik masuk: daftar blueprint, error handler JSON
├── config.py           ← membaca .env
├── db.py               ← koneksi MySQL (PyMySQL) + query_all / query_one / execute / execute_many
├── auth.py             ← @require_api_key (web admin) & @require_firebase_user (Flutter)
├── fcm.py              ← kirim ke FCM HTTP v1 (service account)
├── push.py             ← kirim push ke semua HP beberapa user (dipakai chat)
├── responses.py        ← format JSON seragam {success, message, data}
├── routes/
│   ├── admin_api.py    ← /api/users, /api/devices, /api/notifications, /api/stats
│   ├── mobile_api.py   ← /api/me/...  (profil, device, kotak masuk)
│   ├── chat_api.py     ← /api/me/contacts, /api/me/chats/...  (chat Pertemuan 12)
│   ├── run_api.py      ← /api/me/runs, /api/runs  (pelacak lari Pertemuan 13)
│   └── web.py          ← halaman HTML web admin
├── templates/          ← send, users, devices, history, runs (data diambil via fetch)
├── static/api.js       ← fungsi api() untuk memanggil API dari browser
├── schema.sql          ← struktur database
├── seed.sql            ← data contoh (opsional)
├── schema_chat.sql     ← tabel chat Pertemuan 12
├── schema_lari.sql     ← tabel runs + run_points Pertemuan 13
├── Dockerfile, docker-compose.yml  ← alternatif menjalankan dengan Docker
└── API_Postman_Collection.json
```

## Menjalankan

1. **MySQL**: buka Laragon → *Start All*. Import `schema.sql`, lalu `seed.sql` (opsional),
   lewat HeidiSQL/phpMyAdmin, atau:
   ```bash
   mysql -u root < schema.sql
   mysql -u root < seed.sql
   mysql -u root < schema_chat.sql
   mysql -u root < schema_lari.sql
   ```
2. **Konfigurasi**: salin `.env.example` menjadi `.env`, lalu isi `ADMIN_API_KEY`.
3. **Service account**: memakai `../notification_sender/service-account.json` (materi 7) secara otomatis,
   atau taruh `service-account.json` di folder ini.
4. **Install & jalankan**:
   ```bash
   cd backend_api
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python app.py
   ```
5. Buka http://localhost:5000, isi **API Key** di kanan atas, lalu klik **Simpan**.

Saat start, terminal mencetak alamat untuk emulator (`10.0.2.2`) dan untuk HP fisik (IP WiFi laptop).

## Alternatif: Docker Compose (tanpa Laragon & venv)

Cukup **Docker Desktop**. MySQL, API, dan web admin berjalan dalam container.

```bash
cd backend_api
copy .env.example .env
docker compose up --build
```

| Service | Isi | Dari laptop |
|---|---|---|
| `db`  | MySQL 8.4. `schema.sql` + `seed.sql` + `schema_chat.sql` + `schema_lari.sql` di-import **otomatis** saat pertama kali | `127.0.0.1:3307`, user `root`, password `MYSQL_ROOT_PASSWORD` (default `rahasia`) |
| `api` | Flask `app.py` (API + web admin) | http://localhost:5000, emulator `http://10.0.2.2:5000/api` |

- Folder ini di-mount ke container, jadi perubahan file `.py`/`html`/`js` langsung terpakai (Flask auto-restart).
- `service-account.json` diberikan sebagai *Docker secret* (default `../notification_sender/service-account.json`, ubah lewat `SERVICE_ACCOUNT_PATH`), jadi tidak ikut masuk image. `.env` juga tidak ikut masuk image.
- Port 3307 dipakai agar tidak bentrok dengan MySQL Laragon. Matikan `python app.py` lokal dulu karena sama-sama memakai port 5000.

| Perintah | Fungsi |
|---|---|
| `docker compose up -d --build` | Jalankan di background |
| `docker compose logs -f api` | Lihat log Flask |
| `docker compose down` | Hentikan (data MySQL tetap ada) |
| `docker compose down -v` | Hentikan + **hapus data**. Saat `up` berikutnya, `schema.sql`/`seed.sql`/`schema_chat.sql`/`schema_lari.sql` di-import ulang |
| `docker compose exec db mysql -uroot -prahasia kampus_notif` | Masuk ke console MySQL |

## Endpoint

| Untuk | Header | Endpoint |
|---|---|---|
| Umum | – | `GET /api/health` |
| Web admin | `X-API-Key` | `GET /api/stats`, `GET/PUT/DELETE /api/users[/<id>]`, `GET /api/prodi`, `GET/DELETE /api/devices[/<id>]`, `GET/POST /api/notifications`, `GET /api/notifications/<id>`, `GET /api/runs`, `GET /api/runs/<id>` |
| Aplikasi | `Authorization: Bearer <Firebase ID token>` | `POST /api/me/login`, `GET/PUT /api/me`, `POST/DELETE /api/me/devices`, `GET /api/me/notifications`, `PATCH /api/me/notifications/<id>/read`, `PATCH /api/me/notifications/read-all`, `GET /api/me/contacts`, `GET/POST /api/me/chats`, `GET/POST /api/me/chats/<id>/messages`, `PATCH /api/me/chats/<id>/read`, `POST/GET /api/me/runs`, `GET/DELETE /api/me/runs/<id>` |

Rincian endpoint lama ada di `routes/admin_api.py` dan `routes/mobile_api.py`; endpoint chat ada di `routes/chat_api.py`, endpoint pelacak lari ada di `routes/run_api.py`,
dan contoh request ada di `API_Postman_Collection.json`.

> ⚠️ `.env` dan `service-account.json` berisi rahasia. Keduanya sudah ada di `.gitignore`, jadi jangan dibagikan.

## Pertemuan 13 — Pelacak Lari

Menu **Lari** di aplikasi Flutter dan web admin memakai riwayat lari per user
yang disimpan di server (tabel `runs` dan `run_points`).

1. Import tabel lari sekali ke database `kampus_notif` yang sudah ada
   (tabel lama tidak dihapus/ditimpa):

   ```bash
   mysql -u root kampus_notif < schema_lari.sql
   ```

   Dengan Docker, `schema_lari.sql` ikut di-import otomatis sebagai
   `04-schema_lari.sql` saat volume database masih kosong. Jika database
   Docker sudah ada, jalankan file itu sekali secara manual.
2. Restart backend (`python app.py`), lalu buka web admin dan isi API Key.
   Menu **Lari** menampilkan riwayat lari semua user.
3. Endpoint aplikasi (header `Authorization: Bearer <Firebase ID token>`):

   | Method | Endpoint | Fungsi |
   |---|---|---|
   | POST | `/api/me/runs` | simpan satu lari (ringkasan + semua titik GPS) |
   | GET | `/api/me/runs` | riwayat lari saya + total (`?limit=&before_id=`) |
   | GET | `/api/me/runs/<id>` | detail lari + jalur lengkap + pace tiap km |
   | DELETE | `/api/me/runs/<id>` | hapus lari |

   Endpoint web admin (header `X-API-Key`): `GET /api/runs`
   (`?user_id=&search=`) dan `GET /api/runs/<id>`.
4. Waktu mulai/selesai dikirim aplikasi dalam UTC (akhiran `Z`), disimpan
   sebagai UTC, dan dikirim balik dengan akhiran `Z` agar jam di HP tidak
   bergeser. Kiriman ulang dengan `client_id` yang sama tidak membuat data
   dobel.
