#Main desktop window

from pathlib import Path
from cryptography.exceptions import InvalidTag
from PySide6.QtWidgets import QMainWindow, QWidget, QLabel, QLineEdit, QPushButton, QComboBox, QCheckBox, QFileDialog, QMessageBox, QVBoxLayout, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QPainter, QColor, QPainterPath, QPen
from cryptography_app.services.file_encryption import  encrypt_file, decrypt_file

#Main graphical interface
class MainWindow(QMainWindow):
    def __init__(self): #initialize main window
        super().__init__()
        self.setWindowTitle("Cryptography App")
        self.resize(750, 580)
        self.setMinimumSize(650, 540)
        self._build_ui()
        self._connect_signals()
        self._update_operation()

    #Create and organize all graphical components
    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)        
        layout.setContentsMargins(30, 30, 30, 24)
        layout.setSpacing(16)

        #Heading
        title = QLabel("Cryptography App")        
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        subtitle = QLabel("File encryption and decryption")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        #Operation selection
        layout.addWidget(QLabel("Operation"))
        self.operation_combo = QComboBox()
        self.operation_combo.addItems(["Encrypt", "Decrypt"])
        self.operation_combo.setMinimumHeight(36)
        layout.addWidget(self.operation_combo)

        #Source file
        layout.addWidget(QLabel("Source file"))
        source_layout = QHBoxLayout()
        self.source_input = QLineEdit()
        self.source_input.setReadOnly(True)
        self.source_button = QPushButton("Search")
        self.source_input.setMinimumHeight(36)
        self.source_button.setMinimumSize(90, 36)
        source_layout.addWidget(self.source_input)
        source_layout.addWidget(self.source_button)
        layout.addLayout(source_layout)

        #Destination file
        layout.addWidget(QLabel("Destination file"))
        destination_layout = QHBoxLayout()
        self.destination_input = QLineEdit()
        self.destination_input.setReadOnly(True)
        self.destination_button = QPushButton("Search")
        self.destination_input.setMinimumHeight(36)
        self.destination_button.setMinimumSize(90, 36)
        destination_layout.addWidget(self.destination_input)
        destination_layout.addWidget(self.destination_button)
        layout.addLayout(destination_layout)

        #Password input
        layout.addWidget(QLabel("Password"))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(36)
        layout.addWidget(self.password_input)
        self.show_password_checkbox = QCheckBox("Show password")
        layout.addWidget(self.show_password_checkbox)

        #Exec operation
        self.exec_button = QPushButton("Encrypt files")
        self.exec_button.setMinimumHeight(40)
        layout.addWidget(self.exec_button)
        layout.addStretch()

        #Security info
        security_layout = QHBoxLayout()
        security_layout.setSpacing(6)
        security_label = QLabel("AES-256-GCM · Argon2id · Local processing")
        security_label.setStyleSheet("font-size: 12px;")
        security_layout.addStretch()
        security_layout.addWidget(security_label)
        security_layout.addStretch()
        layout.addLayout(security_layout)
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(9, 9)
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-size: 12px;")
        status_widget = QWidget()
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(6, 0, 0, 0)
        status_layout.setSpacing(6)
        status_layout.addWidget(self.status_indicator)
        status_layout.addWidget(self.status_label)
        self.statusBar().addWidget(status_widget)
        self.statusBar().setStyleSheet("QStatusBar::item { border: none; }")
        self._set_status("Ready")
        layout.activate()
        self.setMinimumSize(self.minimumSize().expandedTo(self.minimumSizeHint()))

    #Connection of UI events to their handlers
    def _connect_signals(self):
        self.operation_combo.currentTextChanged.connect(self._update_operation)
        self.source_button.clicked.connect(self._select_source)
        self.destination_button.clicked.connect(self._select_destination)
        self.show_password_checkbox.toggled.connect(self._toggle_password)
        self.exec_button.clicked.connect(self._exec_operation)

    #Update application status and indicator
    def _set_status(self, message: str, state: str = "Ready"):
        colors = {
        "ready": "#22C55E",
        "processing": "#F59E0B",
        "success": "#22C55E",
        "error": "#EF4444",
        "warning": "#F59E0B",}
        color = colors.get(state, "#22C55E")
        self.status_indicator.setStyleSheet(
            f"background-color: {color};"
            "border-radius: 4px;")
        self.status_label.setText(message)


    #Update interface for the selected operation
    def _update_operation(self):
        operation = self.operation_combo.currentText()
        self.source_input.clear()
        self.destination_input.clear()
        self.password_input.clear()
        self.show_password_checkbox.setChecked(False)

        if operation == "Encrypt":
            self.exec_button.setText("Encrypt File")
            self.source_input.setPlaceholderText("Select a file to encrypt")
            self.destination_input.setPlaceholderText("Choose the encrypted output file")
        else:
            self.exec_button.setText("Decrypt File")
            self.source_input.setPlaceholderText("Select an encrypted .sfe file")
            self.destination_input.setPlaceholderText("Choose the restored output file")
        
        self._set_status("Ready")

    #Open a dialog to select the source file
    def _select_source(self):
        operation = self.operation_combo.currentText()
        
        if operation == "Encrypt":
            file_filter = "All Files (*)"
        else:
            file_filter = "Encrypted Files (*.sfe)"

        file_path, _ = QFileDialog.getOpenFileName(self, "Select Source File", "", file_filter)

        if file_path:
            self.source_input.setText(file_path)
            self.destination_input.clear()

    #Open a dialog to select the output file
    def _select_destination(self):
        operation = self.operation_combo.currentText()
        source = self.source_input.text()
        suggested_path = ""

        if source:
            source_path = Path(source)

            if operation == "Encrypt":
                suggested_path = str(source_path.with_name(source_path.name + ".sfe"))
            else:
                suggested_path = str(source_path.with_suffix(""))

        if operation == "Encrypt":
            file_filter = "Encrypted Files (*.sfe)"
        else:
            file_filter = "All Files (*)"

        file_path, _ = QFileDialog.getSaveFileName(self, "Select Destination File", suggested_path, file_filter)

        if file_path:
            if operation == "Encrypt":
                if not file_path.lower().endswith(".sfe"):
                    file_path += ".sfe"
            self.destination_input.setText(file_path)

    #Show/hide password
    def _toggle_password(self, checked):
        if checked:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

    #Validate inputs and exec selected operation
    def _exec_operation(self):
        source = self.source_input.text()
        destination = self.destination_input.text()
        password = self.password_input.text()
        operation = self.operation_combo.currentText()

        #Validate required inputs
        if not source or not destination or not password:
            QMessageBox.warning(self, "Missing information", "Select a source file destination and enter a password")
            return

        if not Path(source).is_file():
            QMessageBox.warning(self, "Invalid source file", "The selected source file does not exist") 
            return

        if Path(destination).exists():
            QMessageBox.warning(self, "File already exists", "Please choose a different destination file") 
            return
        
        self.exec_button.setEnabled(False)
        self._set_status(f"{operation} operation in progress...", "processing")

        try:
            if operation == "Encrypt":
                encrypt_file(source, destination, password)
            else:
                decrypt_file(source, destination, password)
        except InvalidTag:
            self._set_status("Authentication failed", "error")
            QMessageBox.critical(self, "Authentication failed", "Incorrect password or modified encrypted file")
        
        except FileExistsError:
            self._set_status("Destination already exists", "warning")
            QMessageBox.warning(self, "File Already Exists", "Choose a different destination file. Existing files will not be overwritten")

        except (ValueError, OSError) as error:
            self._set_status("Unexpected error", "error")
            QMessageBox.critical(self, "Operation failed", str(error))

        except Exception:
            self._set_status("Unexpected error", "error")
            QMessageBox.critical(self, "Unxpected Error", "An unexpected error occurred")

        else:
            self._set_status("Operation completed successfully", "success")
            QMessageBox.information(self, "Success", f"{operation} operation completed successfully. \n\nOutput:\n{destination}")

        finally:
            self.password_input.clear()
            self.show_password_checkbox.setChecked(False)
            self.exec_button.setEnabled(True)


















