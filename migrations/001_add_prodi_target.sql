-- Latihan 7b — Kirim Notifikasi per Prodi.
-- Jalankan file ini SEKALI di database yang sudah ada (sudah di-import schema.sql
-- versi lama), agar kolom target_type menerima nilai baru 'prodi':
--   mysql -u root kampus_notif < migrations/001_add_prodi_target.sql
-- Untuk database baru, schema.sql sudah berisi ENUM('user', 'all', 'topic', 'prodi').
USE kampus_notif;

ALTER TABLE notifications
    MODIFY target_type ENUM('user', 'all', 'topic', 'prodi') NOT NULL;
