from flask import Flask, jsonify, request
import pymysql
import os
import sys
import re
from decimal import Decimal, InvalidOperation
from dotenv import load_dotenv

# Menentukan lokasi aplikasi
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
    BASE_DIR = os.path.join(APP_DIR, "server_api")
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Membaca file .env
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH, override=True)

app = Flask(__name__)


# ==========================================
# 1. KONEKSI DATABASE TIDB CLOUD
# ==========================================

def koneksi():
    ca_file = os.getenv("DB_CA")

    if not ca_file:
        raise ValueError("DB_CA belum diatur di file .env")

    if not os.path.isabs(ca_file):
        ca_file = os.path.abspath(
            os.path.join(BASE_DIR, ca_file)
        )

    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        port=int(os.getenv("DB_PORT", "4000")),
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=15,
        ssl={"ca": ca_file},
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )


# ==========================================
# 2. VALIDASI IPK
# ==========================================

def validasi_ipk(nilai):
    try:
        ipk = Decimal(str(nilai))

        if not ipk.is_finite() or ipk < 0 or ipk > 4:
            return None

        return ipk.quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError, TypeError):
        return None


# ==========================================
# 3. VALIDASI EMAIL
# ==========================================

def validasi_email(email):
    if email is None:
        return True

    email = str(email).strip()

    pola = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

    return bool(re.fullmatch(pola, email))


# ==========================================
# 4. TEST KONEKSI DATABASE
# ==========================================

@app.route('/db-test', methods=['GET'])
def test_database():
    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute("SELECT VERSION() AS versi")
        hasil = cursor.fetchone()

        cursor.close()
        db.close()

        return jsonify({
            "status": "berhasil",
            "pesan": "Berhasil terhubung ke TiDB Cloud",
            "database": os.getenv("DB_NAME"),
            "versi": hasil["versi"]
        })

    except Exception as e:
        return jsonify({
            "status": "gagal",
            "pesan": str(e)
        }), 500


# ==========================================
# 5. READ - MENAMPILKAN DATA MAHASISWA
# ==========================================

@app.route('/mahasiswa', methods=['GET'])
def tampil_mahasiswa():
    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM mahasiswa ORDER BY id DESC"
        )

        data = cursor.fetchall()

        cursor.close()
        db.close()

        return jsonify(data)

    except Exception as e:
        return jsonify({
            "pesan": "Gagal mengambil data",
            "error": str(e)
        }), 500


# ==========================================
# 6. CREATE - MENAMBAHKAN DATA MAHASISWA
# ==========================================

@app.route('/mahasiswa', methods=['POST'])
def tambah_mahasiswa():
    data = request.get_json(silent=True)

    if not data or not all(
        data.get(k) for k in
        ['nim', 'nama', 'prodi', 'angkatan']
    ):
        return jsonify({
            "pesan": "Data belum lengkap"
        }), 400

    email = data.get('email')
    email = str(email).strip() if email is not None else None

    if email == "":
        email = None

    if not validasi_email(email):
        return jsonify({
            "pesan": "Format email tidak valid"
        }), 400

    ipk = validasi_ipk(data.get('ipk', '0.00'))

    if ipk is None:
        return jsonify({
            "pesan": "IPK harus berupa angka antara 0.00 sampai 4.00"
        }), 400

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute(
            """
            INSERT INTO mahasiswa
            (nim, nama, prodi, angkatan, ipk, email)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                data['nim'],
                data['nama'],
                data['prodi'],
                data['angkatan'],
                ipk,
                email
            )
        )

        db.commit()

        cursor.close()
        db.close()

        return jsonify({
            "pesan": "Data mahasiswa berhasil ditambahkan",
            "ipk": str(ipk),
            "email": email
        }), 201

    except Exception as e:
        return jsonify({
            "pesan": "Gagal menambahkan data",
            "error": str(e)
        }), 500


# ==========================================
# 7. UPDATE - MENGUBAH DATA MAHASISWA
# ==========================================

@app.route('/mahasiswa/<nim>', methods=['PUT'])
def ubah_mahasiswa(nim):
    data = request.get_json(silent=True)

    if not data or not all(
        data.get(k) for k in
        ['nama', 'prodi', 'angkatan']
    ):
        return jsonify({
            "pesan": "Data belum lengkap"
        }), 400

    email = data.get('email')

    if email is not None:
        email = str(email).strip()

        if email == "":
            email = None

        if not validasi_email(email):
            return jsonify({
                "pesan": "Format email tidak valid"
            }), 400

    ipk = validasi_ipk(data.get('ipk', '0.00'))

    if ipk is None:
        return jsonify({
            "pesan": "IPK harus berupa angka antara 0.00 sampai 4.00"
        }), 400

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute(
            """
            UPDATE mahasiswa
            SET nama=%s,
                prodi=%s,
                angkatan=%s,
                ipk=%s,
                email=COALESCE(%s, email)
            WHERE nim=%s
            """,
            (
                data['nama'],
                data['prodi'],
                data['angkatan'],
                ipk,
                email,
                nim
            )
        )

        db.commit()

        jumlah = cursor.rowcount

        cursor.close()
        db.close()

        if jumlah == 0:
            return jsonify({
                "pesan": "Data tidak ditemukan atau tidak berubah"
            }), 404

        return jsonify({
            "pesan": "Data mahasiswa berhasil diubah",
            "ipk": str(ipk),
            "email": email
        })

    except Exception as e:
        return jsonify({
            "pesan": "Gagal mengubah data",
            "error": str(e)
        }), 500


# ==========================================
# 8. DELETE - MENGHAPUS DATA MAHASISWA
# ==========================================

@app.route('/mahasiswa/<nim>', methods=['DELETE'])
def hapus_mahasiswa(nim):
    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute(
            "DELETE FROM mahasiswa WHERE nim=%s",
            (nim,)
        )

        db.commit()

        jumlah = cursor.rowcount

        cursor.close()
        db.close()

        if jumlah == 0:
            return jsonify({
                "pesan": "Data tidak ditemukan"
            }), 404

        return jsonify({
            "pesan": "Data berhasil dihapus"
        })

    except Exception as e:
        return jsonify({
            "pesan": "Gagal menghapus data",
            "error": str(e)
        }), 500


# ==========================================
# 9. HALAMAN UTAMA
# ==========================================

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "berhasil",
        "pesan": "REST API Sistem Informasi Mahasiswa aktif",
        "database": "TiDB Cloud"
    })


# ==========================================
# 10. MENJALANKAN FLASK
# ==========================================

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )
