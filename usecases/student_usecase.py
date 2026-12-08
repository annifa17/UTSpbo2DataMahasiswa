
# usecases/student_usecase.py

from domain.entities import Mahasiswa
from infrastructure.student_repository import StudentRepository


class StudentUseCase:

    def __init__(self, repository: StudentRepository):
        self.repository = repository

    # READ: Mengambil semua data mahasiswa
    def list_students(self):
        return self.repository.get_all()

    # Validasi data mahasiswa
    def validate_data(self, nim, nama, prodi, angkatan, ipk):

        if not nim or not nama or not prodi or not angkatan or not ipk:
            raise ValueError("Semua field wajib diisi!")

        try:
            angkatan = int(angkatan)
        except ValueError:
            raise ValueError("Angkatan harus berupa angka!")

        try:
            ipk = float(ipk)
        except ValueError:
            raise ValueError("IPK harus berupa angka!")

        if not 0 <= ipk <= 4:
            raise ValueError("IPK harus berada antara 0.00 sampai 4.00!")

        return angkatan, ipk

    # CREATE: Menambahkan mahasiswa
    def create_student(self, nim: str, nama: str, prodi: str, angkatan: int, ipk: float):

        angkatan, ipk = self.validate_data(
            nim, nama, prodi, angkatan, ipk
        )

        mhs = Mahasiswa(
            nim=nim,
            nama=nama,
            prodi=prodi,
            angkatan=angkatan,
            ipk=ipk
        )

        return self.repository.add(mhs)

    # UPDATE: Mengubah data mahasiswa
    def update_student(self, nim: str, nama: str, prodi: str, angkatan: int, ipk: float):

        angkatan, ipk = self.validate_data(
            nim, nama, prodi, angkatan, ipk
        )

        mhs = Mahasiswa(
            nim=nim,
            nama=nama,
            prodi=prodi,
            angkatan=angkatan,
            ipk=ipk
        )

        return self.repository.update(mhs)

    # DELETE: Menghapus mahasiswa
    def delete_student(self, nim: str):

        if not nim:
            raise ValueError("NIM tidak boleh kosong!")

        return self.repository.delete(nim)
