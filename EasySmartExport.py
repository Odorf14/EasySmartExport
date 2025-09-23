import os
import shutil
from datetime import (datetime, timedelta)
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QDateTimeEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import QDateTime
import sys


def copy_logs(base_log_dir, base_dst, start_time, end_time):
    timestamp = datetime.now().strftime("%d-%m-%Y_%H-%M")
    log_dir = os.path.join(base_dst, f"SmartLog_{timestamp}")
    os.makedirs(log_dir, exist_ok=True)
    archive_exists =True

    # Loop through all folders inside base_log_dir
    for folder_name in os.listdir(base_log_dir):
        folder_path = os.path.join(base_log_dir, folder_name)

        if os.path.isdir(folder_path) and folder_name.upper() in [ #cambiarlo para que cheque si no existe archive
                    "AUTOREMOVE", "COMPLETEDORDERS", "CONCATENATIONDIAGNOSTICS",
                     "DEADLOCK", "GUI", "HYBRIDEASYWAY","SMR", "UWBCHANNEL" 
                     ]:
            archives_path = folder_path
            archive_exists = False
            if not os.path.exists(archives_path):
                continue
        elif os.path.isdir(folder_path):
            # Look for 'archives' inside this folder
            archives_path = os.path.join(folder_path, "archives")
            archive_exists = True
            if not os.path.exists(archives_path):
                continue

        dst_subdir = os.path.join(log_dir, folder_name)
        os.makedirs(dst_subdir, exist_ok=True)
        onetime = False # To include only the first file after end_time   

        for filename in os.listdir(archives_path):
            src_path = os.path.join(archives_path, filename)

            if os.path.isfile(src_path):
                mtime = datetime.fromtimestamp(os.path.getmtime(src_path))

                if (start_time <= mtime <= end_time) or not archive_exists:
                    dst_path = os.path.join(dst_subdir, filename)
                    shutil.copy2(src_path, dst_path)
                    print(f"Copied {filename} -> {dst_subdir}")
                elif not onetime and mtime > end_time and (mtime - end_time) <= dateTolerance:
                    # Include first file just after end_time
                    dst_path = os.path.join(dst_subdir, filename)
                    shutil.copy2(src_path, dst_path)
                    print(f"Copied first file over end_time: {filename} -> {dst_subdir}")
                    onetime = True

    print(f"All files copied into: {log_dir}")

    stupfilename = f"Startup_{timestamp}.start"
    folders = [name for name in os.listdir(log_dir) if os.path.isdir(os.path.join(log_dir, name))]

    with open (os.path.join(log_dir,stupfilename), "w") as f:
           f.write(f"FROM={start_time.strftime("%d/%m/%Y %H:%M:%S")}\n")
           f.write(f"TO={end_time.strftime("%d/%m/%Y %H:%M:%S")}\n")
           f.write(f"LOGS={','.join(folders)}")
    print("Startup file created")

#GUI CLASS
class EasySmartExport(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Easy Smart log exporter")

        layout = QVBoxLayout()

        # Start datetime
        layout.addWidget(QLabel("Start Time:"))
        self.start_picker = QDateTimeEdit(QDateTime.currentDateTime())
        self.start_picker.setDisplayFormat("dd-MM-yyyy HH:mm")
        self.start_picker.setCalendarPopup(True)
        layout.addWidget(self.start_picker)

        # End datetime
        layout.addWidget(QLabel("End Time:"))
        self.end_picker = QDateTimeEdit(QDateTime.currentDateTime())
        self.end_picker.setDisplayFormat("dd-MM-yyyy HH:mm")
        self.end_picker.setCalendarPopup(True)
        layout.addWidget(self.end_picker)

        # Export button
        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self.run_export)
        layout.addWidget(self.export_btn)

        self.setLayout(layout)

    def run_export(self):
        # Get start and end datetime from the pickers
        start = self.start_picker.dateTime().toPyDateTime()
        end = self.end_picker.dateTime().toPyDateTime()

        copy_logs(base_log_dir, desktop, start, end)
        
        QMessageBox.information(self, "Done", "Log export completed!")


# Main execution
# -----------------------------
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
base_log_dir = r"C:\log"
dateTolerance = timedelta(minutes=30)

app = QApplication(sys.argv)
window = EasySmartExport()
window.show()
sys.exit(app.exec())