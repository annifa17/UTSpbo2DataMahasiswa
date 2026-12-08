
# domain/entities.py

class Mahasiswa:

    def __init__(
        self,
        nim: str,
        nama: str,
        prodi: str,
        angkatan: int,
        ipk: float = 0.00
    ):
        self.nim = nim
        self.nama = nama
        self.prodi = prodi
        self.angkatan = angkatan
        self.ipk = float(ipk)

    def to_dict(self):
        return {
            "nim": self.nim,
            "nama": self.nama,
            "prodi": self.prodi,
            "angkatan": self.angkatan,
            "ipk": self.ipk
        }
