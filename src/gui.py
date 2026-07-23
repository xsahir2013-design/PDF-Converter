import os
import sys

# Add the project root to sys.path to fix ModuleNotFoundError
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.pdf_reader import extract_text
from src.parsers.header_parser import parse_header
from src.parsers.taxpayer_parser import parse_taxpayers
from src.exporters.excel_exporter import export_excel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.pdf_file = ""
        self.output_folder = ""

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
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        central.setLayout(layout)

        self.btn_pdf.clicked.connect(self.select_pdf)
        self.btn_folder.clicked.connect(self.select_folder)
        self.btn_convert.clicked.connect(self.convert_pdf)

    def write_log(self, text):
        self.log.append(text)
        QApplication.processEvents()

    def select_pdf(self):
        file, _ = QFileDialog.getOpenFileName(
            self,
            "Select CPR PDF",
            "",
            "PDF Files (*.pdf)",
            options=QFileDialog.DontUseNativeDialog
        )

        if file:
            self.pdf_file = file
            self.write_log(f"PDF Selected:\n{file}")

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Output Folder",
            options=QFileDialog.ShowDirsOnly | QFileDialog.DontUseNativeDialog
        )

        if folder:
            self.output_folder = folder
            self.write_log(f"Output Folder:\n{folder}")

    def convert_pdf(self):

        if not self.pdf_file:
            QMessageBox.warning(self, "Warning", "Please select a PDF file.")
            return

        if not self.output_folder:
            QMessageBox.warning(self, "Warning", "Please select an output folder.")
            return

        try:

            self.progress.setValue(10)
            self.write_log("Reading PDF...")

            text = extract_text(self.pdf_file)

            self.progress.setValue(40)
            self.write_log("Parsing header...")

            header = parse_header(text)

            self.progress.setValue(60)
            self.write_log("Parsing taxpayers...")

            taxpayers = parse_taxpayers(text)

            self.progress.setValue(80)

            output_file = os.path.join(
                self.output_folder,
                "CPR_Result.xlsx"
            )

            self.write_log("Exporting Excel...")

            export_excel(
                header,
                taxpayers,
                output_file
            )

            self.progress.setValue(100)

            self.write_log("")
            self.write_log("Conversion completed successfully.")
            self.write_log(output_file)

            QMessageBox.information(
                self,
                "Completed",
                f"Excel saved to:\n\n{output_file}"
            )

        except Exception as e:
            self.progress.setValue(0)
            self.write_log(str(e))

            QMessageBox.critical(
                self,
                "Error",
                str(e)
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())