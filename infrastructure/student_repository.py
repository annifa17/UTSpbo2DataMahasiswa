
# infrastructure/student_repository.py

import requests
from domain.entities import Mahasiswa


class StudentRepository:

    def __init__(self):
        self.api_url = "http://127.0.0.1:5000/mahasiswa"

    # READ: Mengambil semua data mahasiswa
    def get_all(self):
        try:
            response = requests.get(
                self.api_url,
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            return [
                Mahasiswa(
                    nim=mhs["nim"],
                    nama=mhs["nama"],
                    prodi=mhs["prodi"],
                    angkatan=mhs["angkatan"],
                    ipk=float(mhs.get("ipk", 0.00))
                )
                for mhs in data
            ]

        except requests.exceptions.RequestException as e:
            print("Error mengambil data:", e)
            return []

    # CREATE: Menambahkan mahasiswa
    def add(self, mhs: Mahasiswa):
        try:
            data = {
                "nim": mhs.nim,
                "nama": mhs.nama,
                "prodi": mhs.prodi,
                "angkatan": mhs.angkatan,
                "ipk": mhs.ipk
            }

            response = requests.post(
                self.api_url,
                json=data,
                timeout=10
            )

            response.raise_for_status()
            return True

        except requests.exceptions.RequestException as e:
            print("Error menambahkan data:", e)
            return False

    # UPDATE: Mengubah data mahasiswa
    def update(self, mhs: Mahasiswa):
        try:
            data = {
                "nama": mhs.nama,
                "prodi": mhs.prodi,
                "angkatan": mhs.angkatan,
                "ipk": mhs.ipk
            }

            response = requests.put(
                f"{self.api_url}/{mhs.nim}",
                json=data,
                timeout=10
            )

            response.raise_for_status()
            return True

        except requests.exceptions.RequestException as e:
            print("Error mengubah data:", e)
            return False

    # DELETE: Menghapus data mahasiswa
    def delete(self, nim: str):
        try:
            response = requests.delete(
                f"{self.api_url}/{nim}",
                timeout=10
            )

            response.raise_for_status()
            return True

        except requests.exceptions.RequestException as e:
            print("Error menghapus data:", e)
            return False
