from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QPushButton,
    QTextEdit,
    QProgressBar,
    QLabel,
    QFileDialog,
    QVBoxLayout,
    QHBoxLayout,
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("PDF Converter Pro")
        self.resize(900, 600)

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout()

        title = QLabel("PDF Converter Pro")
        title.setStyleSheet("font-size:24px;font-weight:bold;")

        layout.addWidget(title)

        buttons = QHBoxLayout()

        self.btn_pdf = QPushButton("Select PDF")
        self.btn_folder = QPushButton("Select Output Folder")
        self.btn_convert = QPushButton("Convert")

        buttons.addWidget(self.btn_pdf)
        buttons.addWidget(self.btn_folder)
        buttons.addWidget(self.btn_convert)

        layout.addLayout(buttons)

        self.progress = QProgressBar()
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        central.setLayout(layout)

        self.btn_pdf.clicked.connect(self.select_pdf)
        self.btn_folder.clicked.connect(self.select_folder)

    def select_pdf(self):
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Select CPR PDF",
            "",
            "PDF Files (*.pdf)"
        )

        if file:
            self.log.append(f"PDF Selected:\n{file}\n")

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder"
        )

        if folder:
            self.log.append(f"Output Folder:\n{folder}\n")
import sys
from PySide6.QtWidgets import QApplication

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())