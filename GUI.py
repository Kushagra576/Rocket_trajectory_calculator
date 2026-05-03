import csv
import os
import sys
from datetime import datetime
from logic import calculate_trajectory 

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QFormLayout,
    QMessageBox
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class MainWindow(QMainWindow):
    """
    Main application window for the Rocket Trajectory calculator.

    This class handles:
    - User input through the GUI
    - Input validation
    - Displaying results (distance and height)
    - Plotting the trajectory graph
    - Saving each run to a CSV file
    """
        
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Rocket Trajectory")
        self.setFixedSize(700, 650)

        container = QWidget()
        self.setCentralWidget(container)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(20)
        container.setLayout(main_layout)

        title_label = QLabel("Please Enter Your Information")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        main_layout.addWidget(title_label)

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        self.input1 = QLineEdit()
        self.input2 = QLineEdit()
        self.input3 = QLineEdit()
        self.input4 = QLineEdit()

        self.input1.setPlaceholderText("Example: 50-200 m/s")
        self.input2.setPlaceholderText("Example: 45°, 60°, 90°")
        self.input3.setPlaceholderText("Set to 9.81 m/s²")
        self.input4.setPlaceholderText("Example: 0.1")

        form_layout.addRow("Launch Speed:", self.input1)
        form_layout.addRow("Launch Angle:", self.input2)
        form_layout.addRow("Gravity:", self.input3)
        form_layout.addRow("Time Steps:", self.input4)

        main_layout.addLayout(form_layout)

        enter_button = QPushButton("Enter")
        enter_button.setFixedHeight(45)
        enter_button.clicked.connect(self.submit_inputs)
        main_layout.addWidget(enter_button)

        self.result_label = QLabel("")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setWordWrap(True)
        main_layout.addWidget(self.result_label)

        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(250)
        main_layout.addWidget(self.canvas)


        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: white;
                font-size: 14px;
            }
            QLineEdit {
                background-color: #2b2b2b;
                color: white;
                border: 1px solid #555;
                border-radius: 8px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid #4da6ff;
            }
            QPushButton {
                background-color: #4da6ff;
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3399ff;
            }
                           
            QMessageBox {
                background-color: white;
            }

            QMessageBox QLabel {
                color: black;
            }
        """)


    def submit_inputs(self) -> None:
        """
    Handles user input when the Enter button is clicked.

    This method:
    - Retrieves and validates user inputs
    - Calls the trajectory calculation function
    - Displays results in the GUI
    - Saves the run data to a CSV file
    - Updates the trajectory graph

    Raises:
        ValueError: If inputs cannot be converted to float
    """

        try:
            launch_speed = float(self.input1.text().strip())
            launch_angle = float(self.input2.text().strip())
            gravity = float(self.input3.text().strip())
            time_steps = float(self.input4.text().strip())
        except ValueError:
            QMessageBox.warning(self, "Error", "Please enter valid numbers in all fields")
            return

        if launch_speed <= 0:
            QMessageBox.warning(self, "Error", "Speed must be greater than 0")
            return

        if gravity <= 0:
            QMessageBox.warning(self, "Error", "Gravity must be positive")
            return

        if launch_angle < 0 or launch_angle > 90:
            QMessageBox.warning(self, "Error", "Angle must be between 0 and 90 degrees")
            return

        if time_steps <= 0:
            QMessageBox.warning(self, "Error", "Time step must be greater than 0")
            return

        x_vals, y_vals = calculate_trajectory(
            launch_angle,
            launch_speed,
            gravity,
            time_steps
        )

        max_height = max(y_vals)
        distance = x_vals[-1]
        
        message = (
            f"Final Distance: {distance:.2f} m\n"
            f"Max Height: {max_height:.2f} m"
        )

        self.result_label.setText(message)

        self.save_run_to_csv(
            launch_speed,
            launch_angle,
            gravity,
            time_steps,
            distance,
            max_height
        )

        self.update_graph(x_vals, y_vals)

    def save_run_to_csv(
        self,
        launch_speed,
        launch_angle,
        gravity,
        time_step,
        distance,
        max_height
    ):
        
        """
    Saves a single trajectory run to a CSV file.

    If the file does not exist, it creates one and adds headers.
    Otherwise, it appends the new run.

    Args:
        launch_speed (float): Initial velocity of the rocket
        launch_angle (float): Launch angle in degrees
        gravity (float): Gravitational acceleration
        time_step (float): Time interval for simulation
        distance (float): Final horizontal distance traveled
        max_height (float): Maximum height reached
    """

        file_name = os.path.join(os.path.dirname(__file__), "rocket_runs.csv")

        row = [
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            launch_speed,
            launch_angle,
            gravity,
            time_step,
            round(distance, 2),
            round(max_height, 2)
        ]

        header = [
            "timestamp",
            "launch_speed",
            "launch_angle",
            "gravity",
            "time_step",
            "final_distance",
            "max_height"
        ]

        try:
            file_exists = False
            try:
                with open(file_name, "r", newline="") as file:
                    file_exists = True
            except FileNotFoundError:
                pass

            with open(file_name, "a", newline="") as file:
                writer = csv.writer(file)

                if not file_exists:
                    writer.writerow(header)

                writer.writerow(row)

        except Exception as error:
            self.result_label.setText(
                self.result_label.text() + f"\n\nCSV save error: {error}"
            )

    def update_graph(self, x_vals: list[float], y_vals: list[float]) -> None:
        """
    Updates the matplotlib graph with the trajectory data.

    Args:
        x_vals (list[float]): Horizontal distance values
        y_vals (list[float]): Vertical height values
    """

        self.figure.clear()

        ax = self.figure.add_subplot(111)
        ax.plot(x_vals, y_vals)

        ax.set_title("Rocket Trajectory")
        ax.set_xlabel("Distance (m)")
        ax.set_ylabel("Height (m)")
        ax.grid(True)

        self.figure.tight_layout()
        self.canvas.draw()
