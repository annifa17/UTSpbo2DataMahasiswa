
# main.py

import threading
from werkzeug.serving import make_server

from server_api.app import app as flask_app

from infrastructure.student_repository import StudentRepository
from usecases.student_usecase import StudentUseCase
from presentation.views.student_view import StudentView
from presentation.controllers.student_controller import StudentController


def main():

    # 1. Menjalankan Flask API di background
    print("Menjalankan Flask API...")

    api_server = make_server(
        "0.0.0.0",
        5000,
        flask_app
    )

    api_thread = threading.Thread(
        target=api_server.serve_forever,
        daemon=True
    )

    api_thread.start()

    print("Flask API berhasil dijalankan!")

    # 2. Initialize Repository
    repo = StudentRepository()

    # 3. Initialize Use Case
    usecase = StudentUseCase(repo)

    # 4. Initialize View & Controller
    view = StudentView()
    controller = StudentController(usecase, view)

    # 5. Load Data
    controller.load_students()

    # 6. Menjalankan aplikasi desktop
    try:
        view.mainloop()
    finally:
        api_server.shutdown()


if __name__ == "__main__":
    main()
