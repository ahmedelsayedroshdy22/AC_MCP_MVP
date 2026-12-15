"""AudioCodes MCP Desktop entry point. No user-defined classes."""
import multiprocessing
import sys
from pathlib import Path

ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

def run_server_mode():
    from mcp_server.server import run_server
    run_server()

def run_gui():
    from PySide6.QtCore import QProcess, QProcessEnvironment
    from PySide6.QtWidgets import (
        QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
        QPushButton, QTabWidget, QFormLayout, QTableWidget, QTableWidgetItem,
        QMessageBox, QPlainTextEdit, QComboBox, QCheckBox, QHeaderView,
        QGroupBox
    )
    from app.config_manager import load_config, save_config, add_device, remove_device, CONFIG_PATH
    from security.credentials import set_device_password, delete_device_password, get_or_create_mcp_token

    app = QApplication(sys.argv)
    app.setApplicationName("AudioCodes MCP")
    cfg = load_config()
    process = QProcess()
    process.setProcessChannelMode(QProcess.MergedChannels)

    window = QWidget()
    window.setWindowTitle("AudioCodes MCP Desktop")
    window.resize(900, 680)
    outer = QVBoxLayout(window)

    header = QHBoxLayout()
    heading = QLabel("AudioCodes MCP")
    heading.setStyleSheet("font-size: 23px; font-weight: 700;")
    server_state = QLabel("● Stopped")
    server_state.setStyleSheet("color: #b45309; font-weight: 600;")
    header.addWidget(heading)
    header.addStretch()
    header.addWidget(server_state)
    outer.addLayout(header)

    tabs = QTabWidget()
    outer.addWidget(tabs)

    # Server tab
    server_tab = QWidget()
    server_layout = QVBoxLayout(server_tab)
    server_group = QGroupBox("Local MCP server")
    server_form = QFormLayout(server_group)
    host_input = QLineEdit(cfg["server"].get("host", "127.0.0.1"))
    port_input = QLineEdit(str(cfg["server"].get("port", 8000)))
    transport = QComboBox()
    transport.addItem("Streamable HTTP", "streamable-http")
    server_form.addRow("Bind address", host_input)
    server_form.addRow("Port", port_input)
    server_form.addRow("Transport", transport)
    server_layout.addWidget(server_group)

    endpoint = QLabel(f"http://{host_input.text()}:{port_input.text()}/mcp")
    endpoint.setTextInteractionFlags(__import__("PySide6.QtCore", fromlist=["Qt"]).Qt.TextSelectableByMouse)
    endpoint.setStyleSheet("padding: 10px; background: #eef2f7; border-radius: 6px;")
    server_layout.addWidget(QLabel("MCP endpoint"))
    server_layout.addWidget(endpoint)

    auth_check = QCheckBox("Require bearer-token authentication")
    auth_check.setChecked(cfg.get("security", {}).get("authentication", True))
    server_layout.addWidget(auth_check)

    token_row = QHBoxLayout()
    token_input = QLineEdit(get_or_create_mcp_token())
    token_input.setReadOnly(True)
    token_input.setEchoMode(QLineEdit.Password)
    reveal_token_btn = QPushButton("Show token")
    copy_token_btn = QPushButton("Copy token")
    token_row.addWidget(token_input)
    token_row.addWidget(reveal_token_btn)
    token_row.addWidget(copy_token_btn)
    server_layout.addWidget(QLabel("MCP bearer token (keep this secret)"))
    server_layout.addLayout(token_row)
    reveal_token_btn.clicked.connect(lambda: token_input.setEchoMode(
        QLineEdit.Normal if token_input.echoMode() == QLineEdit.Password else QLineEdit.Password))
    copy_token_btn.clicked.connect(lambda: QApplication.clipboard().setText(token_input.text()))

    server_buttons = QHBoxLayout()
    start_btn = QPushButton("Start MCP Server")
    stop_btn = QPushButton("Stop Server")
    stop_btn.setEnabled(False)
    save_server_btn = QPushButton("Save Settings")
    server_buttons.addWidget(start_btn)
    server_buttons.addWidget(stop_btn)
    server_buttons.addWidget(save_server_btn)
    server_layout.addLayout(server_buttons)
    server_layout.addStretch()
    tabs.addTab(server_tab, "MCP Server")

    def refresh_endpoint():
        endpoint.setText(f"http://{host_input.text()}:{port_input.text()}/mcp")
    host_input.textChanged.connect(lambda _=None: refresh_endpoint())
    port_input.textChanged.connect(lambda _=None: refresh_endpoint())

    def persist_server():
        try:
            port = int(port_input.text())
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            QMessageBox.warning(window, "Invalid port", "Enter a port between 1 and 65535.")
            return False
        cfg["server"] = {"host": host_input.text().strip() or "127.0.0.1",
                         "port": port, "transport": "streamable-http"}
        cfg.setdefault("security", {})["authentication"] = auth_check.isChecked()
        save_config(cfg)
        return True

    def start_server():
        if not persist_server():
            return
        if process.state() != QProcess.NotRunning:
            return
        env = QProcessEnvironment.systemEnvironment()
        env.insert("AUDIOCODES_MCP_CONFIG", str(CONFIG_PATH))
        process.setProcessEnvironment(env)
        process.setWorkingDirectory(str(ROOT))
        if getattr(sys, "frozen", False):
            process.start(sys.executable, ["--server"])
        else:
            process.start(sys.executable, ["-m", "mcp_server.server"])
        if not process.waitForStarted(3000):
            QMessageBox.critical(window, "Server error", process.errorString())
            return
        server_state.setText("● Starting")
        server_state.setStyleSheet("color: #b45309; font-weight: 600;")
        start_btn.setEnabled(False)
        stop_btn.setEnabled(True)

    def stop_server():
        if process.state() != QProcess.NotRunning:
            process.terminate()
            if not process.waitForFinished(3000):
                process.kill()
        server_state.setText("● Stopped")
        server_state.setStyleSheet("color: #b45309; font-weight: 600;")
        start_btn.setEnabled(True)
        stop_btn.setEnabled(False)

    start_btn.clicked.connect(start_server)
    stop_btn.clicked.connect(stop_server)
    save_server_btn.clicked.connect(lambda: persist_server() and QMessageBox.information(window, "Saved", "Server settings saved."))

    # Devices tab
    devices_tab = QWidget()
    devices_layout = QVBoxLayout(devices_tab)
    devices_table = QTableWidget(0, 4)
    devices_table.setHorizontalHeaderLabels(["Name", "Device ID", "Base URL", "TLS verification"])
    devices_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    devices_layout.addWidget(devices_table)

    device_form_group = QGroupBox("Add / update AudioCodes device")
    device_form = QFormLayout(device_form_group)
    name_input, id_input, url_input, user_input, password_input = [QLineEdit() for _ in range(5)]
    password_input.setEchoMode(QLineEdit.Password)
    tls_check = QCheckBox("Verify TLS certificates")
    tls_check.setChecked(True)
    device_form.addRow("Display name", name_input)
    device_form.addRow("Device ID (unique)", id_input)
    device_form.addRow("Base URL", url_input)
    device_form.addRow("Username", user_input)
    device_form.addRow("Password", password_input)
    device_form.addRow("", tls_check)
    devices_layout.addWidget(device_form_group)

    device_buttons = QHBoxLayout()
    add_btn = QPushButton("Save Device")
    remove_btn = QPushButton("Remove Selected")
    device_buttons.addWidget(add_btn)
    device_buttons.addWidget(remove_btn)
    devices_layout.addLayout(device_buttons)
    tabs.addTab(devices_tab, "Devices")

    def refresh_devices():
        devices_table.setRowCount(0)
        for device in cfg.get("devices", []):
            row = devices_table.rowCount()
            devices_table.insertRow(row)
            values = [device.get("name", ""), device.get("id", ""),
                      device.get("base_url", ""), "Yes" if device.get("verify_tls", True) else "No"]
            for col, value in enumerate(values):
                devices_table.setItem(row, col, QTableWidgetItem(str(value)))

    def save_device():
        name = name_input.text().strip()
        device_id = id_input.text().strip()
        base_url = url_input.text().strip().rstrip("/")
        username = user_input.text().strip()
        password = password_input.text()
        if not all([name, device_id, base_url, username]):
            QMessageBox.warning(window, "Missing information", "Name, device ID, base URL and username are required.")
            return
        if not base_url.startswith(("http://", "https://")):
            QMessageBox.warning(window, "Invalid URL", "Base URL must start with http:// or https://.")
            return
        if not password and not any(d.get("id") == device_id for d in cfg.get("devices", [])):
            QMessageBox.warning(window, "Password required", "Enter a password for a new device.")
            return
        try:
            add_device(cfg, {"id": device_id, "name": name, "base_url": base_url,
                             "username": username, "verify_tls": tls_check.isChecked()})
            if password:
                set_device_password(device_id, password)
            save_config(cfg)
            password_input.clear()
            refresh_devices()
            QMessageBox.information(window, "Saved", "Device configuration saved. Password is stored in Windows Credential Manager.")
        except Exception as exc:
            QMessageBox.critical(window, "Could not save device", str(exc))

    def delete_selected():
        row = devices_table.currentRow()
        if row < 0:
            return
        device_id_item = devices_table.item(row, 1)
        if not device_id_item:
            return
        device_id = device_id_item.text()
        answer = QMessageBox.question(window, "Remove device", f"Remove {device_id}?")
        if answer == QMessageBox.Yes:
            remove_device(cfg, device_id)
            delete_device_password(device_id)
            save_config(cfg)
            refresh_devices()

    add_btn.clicked.connect(save_device)
    remove_btn.clicked.connect(delete_selected)
    refresh_devices()

    # Logs tab
    logs_tab = QWidget()
    logs_layout = QVBoxLayout(logs_tab)
    logs = QPlainTextEdit()
    logs.setReadOnly(True)
    logs_layout.addWidget(logs)
    tabs.addTab(logs_tab, "Logs")
    process.readyReadStandardOutput.connect(lambda: logs.appendPlainText(bytes(process.readAllStandardOutput()).decode(errors="replace").rstrip()))
    process.finished.connect(lambda *_: (server_state.setText("● Stopped"),
                                          server_state.setStyleSheet("color: #b45309; font-weight: 600;"),
                                          start_btn.setEnabled(True), stop_btn.setEnabled(False)))
    process.errorOccurred.connect(lambda *_: logs.appendPlainText(f"Process error: {process.errorString()}"))

    def shutdown_server():
        if process.state() != QProcess.NotRunning:
            process.terminate()
            if not process.waitForFinished(3000):
                process.kill()
    app.aboutToQuit.connect(shutdown_server)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    multiprocessing.freeze_support()
    if "--server" in sys.argv:
        run_server_mode()
    else:
        run_gui()
