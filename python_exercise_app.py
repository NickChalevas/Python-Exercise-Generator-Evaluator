import sys
import json
import requests
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QMessageBox, QScrollArea
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

# Worker thread to handle API calls without freezing the GUI
class ApiWorker(QThread):
    # Signals for success, error, and completion
    result_ready = pyqtSignal(str, bool) # (text, is_exercise_generation)
    error_occurred = pyqtSignal(str)
    finished = pyqtSignal()

    # Hardcoded OpenRouter API key and model
    # IMPORTANT: Replace "YOUR_OPENROUTER_API_KEY_HERE" with your actual OpenRouter API Key
    # For security in a real application, consider more secure ways to manage API keys.
    OPENROUTER_API_KEY = ""
    OPENROUTER_MODEL = "deepseek/deepseek-r1-0528:free" # Or another suitable model like "mistralai/mistral-7b-instruct-v0.2"

    def __init__(self, prompt, is_exercise_generation):
        super().__init__()
        self.prompt = prompt
        self.is_exercise_generation = is_exercise_generation
        # OpenRouter API endpoint
        self.api_url = f"https://openrouter.ai/api/v1/chat/completions"

    def run(self):
        try:
            # Construct the payload for the OpenRouter API request
            payload = {
                "model": self.OPENROUTER_MODEL,
                "messages": [{"role": "user", "content": self.prompt}],
                "stream": False # OpenRouter supports streaming, but for simplicity, we'll use non-streaming
            }
            headers = {
                'Authorization': f'Bearer {self.OPENROUTER_API_KEY}',
                'Content-Type': 'application/json'
            }

            # Make the API call
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status() # Raise an exception for HTTP errors

            result = response.json()

            # Parse the response and emit the result
            if result.get('choices') and len(result['choices']) > 0 and \
               result['choices'][0].get('message') and \
               result['choices'][0]['message'].get('content'):
                text = result['choices'][0]['message']['content']
                self.result_ready.emit(text, self.is_exercise_generation)
            else:
                self.error_occurred.emit('Unexpected OpenRouter API response structure or no content.')

        except requests.exceptions.RequestException as e:
            self.error_occurred.emit(f"Network or API request error: {e}")
        except json.JSONDecodeError:
            self.error_occurred.emit("Failed to parse API response (invalid JSON).")
        except Exception as e:
            self.error_occurred.emit(f"An unexpected error occurred: {e}")
        finally:
            self.finished.emit() # Signal that the thread has finished

class PythonExerciseApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python Exercise Generator & Evaluator (PyQt5)")
        self.setGeometry(100, 100, 1000, 700) # x, y, width, height

        self.exercise_prompt = ""
        self.worker_thread = None

        self.init_ui()

    def init_ui(self):
        # Main layout
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)

        # Title
        title_label = QLabel("<h1>Python Exercise App</h1>")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Note about hardcoded API key
        api_note_label = QLabel(
            "<p style='color: #888; font-size: 12px; text-align: center;'>"
            "API Key is hardcoded from OpenRouter. Remember to replace the placeholder in the code."
            "</p>"
        )
        main_layout.addWidget(api_note_label)

        # Generate Exercise Button
        self.generate_button = QPushButton("Generate New Exercise")
        self.generate_button.clicked.connect(self.generate_exercise)
        self.generate_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.generate_button)

        # Exercise Display
        exercise_label = QLabel("<h2>Exercise:</h2>")
        main_layout.addWidget(exercise_label)
        self.exercise_display = QTextEdit()
        self.exercise_display.setReadOnly(True)
        self.exercise_display.setPlaceholderText("Click 'Generate New Exercise' to get started.")
        self.exercise_display.setStyleSheet("background-color: #e0f7fa; border: 1px solid #b2ebf2; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.exercise_display)

        # User Code Editor
        user_code_label = QLabel("<h2>Your Python Code:</h2>")
        main_layout.addWidget(user_code_label)
        self.user_code_editor = QTextEdit()
        self.user_code_editor.setPlaceholderText("Write your Python solution here...")
        self.user_code_editor.setStyleSheet("font-family: 'Consolas', 'Courier New', monospace; font-size: 14px; background-color: #f0f0f0; border: 1px solid #ccc; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.user_code_editor)

        # Submit Solution Button
        self.submit_button = QPushButton("Submit Solution")
        self.submit_button.clicked.connect(self.evaluate_solution)
        self.submit_button.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.submit_button)

        # Loading/Error/Feedback Status
        self.status_label = QLabel("Ready.")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: gray; font-style: italic;")
        main_layout.addWidget(self.status_label)

        # Feedback Display
        feedback_label = QLabel("<h2>AI Feedback:</h2>")
        main_layout.addWidget(feedback_label)
        self.feedback_display = QTextEdit()
        self.feedback_display.setReadOnly(True)
        self.feedback_display.setPlaceholderText("Feedback will appear here after submission.")
        self.feedback_display.setStyleSheet("background-color: #f3e5f5; border: 1px solid #e1bee7; padding: 10px; border-radius: 5px;")
        main_layout.addWidget(self.feedback_display)

        # Adjust stretch factors for better layout
        main_layout.setStretchFactor(self.exercise_display, 2)
        main_layout.setStretchFactor(self.user_code_editor, 4)
        main_layout.setStretchFactor(self.feedback_display, 3)

        self.update_button_states()

    def update_button_states(self):
        # Enable/disable buttons based on loading state and content
        self.generate_button.setEnabled(not self.worker_thread)
        self.submit_button.setEnabled(bool(self.exercise_prompt) and bool(self.user_code_editor.toPlainText().strip()) and not self.worker_thread)

    def show_message(self, title, message, icon=QMessageBox.Information):
        msg_box = QMessageBox()
        msg_box.setIcon(icon)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec_()

    def handle_api_result(self, text, is_exercise_generation):
        if is_exercise_generation:
            self.exercise_prompt = text
            self.exercise_display.setText(text)
            self.user_code_editor.clear()
            self.feedback_display.clear()
            self.status_label.setText("Exercise generated! Now write your code.")
        else:
            self.feedback_display.setText(text)
            self.status_label.setText("Evaluation complete!")
        self.update_button_states()

    def handle_api_error(self, message):
        self.show_message("API Error", message, QMessageBox.Critical)
        self.status_label.setText(f"Error: {message}")
        self.update_button_states()

    def handle_api_finished(self):
        self.worker_thread = None # Clear the worker thread reference
        self.update_button_states()

    def generate_exercise(self):
        # Check if the API key placeholder has been replaced
        if ApiWorker.OPENROUTER_API_KEY == "YOUR_OPENROUTER_API_KEY_HERE":
            self.show_message("API Key Not Set",
                              "Please replace 'YOUR_OPENROUTER_API_KEY_HERE' "
                              "in the code with your actual OpenRouter API Key.",
                              QMessageBox.Warning)
            return

        self.status_label.setText("Generating exercise...")
        self.exercise_display.clear()
        self.feedback_display.clear()
        self.user_code_editor.clear()
        self.exercise_prompt = "" # Clear previous prompt
        self.update_button_states()

        prompt = """Generate a Python programming exercise. The exercise should be clear, concise, and challenging enough for an intermediate Python programmer. It can be either a command-line application or a simple GUI application using Tkinter. Do NOT provide a solution.
Example Exercise:
Write a Python function `factorial(n)` that calculates the factorial of a non-negative integer `n`.
---
Your Exercise:"""

        self.worker_thread = ApiWorker(prompt, True) # No API key passed, it's hardcoded
        self.worker_thread.result_ready.connect(self.handle_api_result)
        self.worker_thread.error_occurred.connect(self.handle_api_error)
        self.worker_thread.finished.connect(self.handle_api_finished)
        self.worker_thread.start()

    def evaluate_solution(self):
        # Check if the API key placeholder has been replaced
        if ApiWorker.OPENROUTER_API_KEY == "YOUR_OPENROUTER_API_KEY_HERE":
            self.show_message("API Key Not Set",
                              "Please replace 'YOUR_OPENROUTER_API_KEY_HERE' "
                              "in the code with your actual OpenRouter API Key.",
                              QMessageBox.Warning)
            return
        if not self.exercise_prompt:
            self.show_message("No Exercise", "Please generate an exercise first.", QMessageBox.Warning)
            return
        if not self.user_code_editor.toPlainText().strip():
            self.show_message("No Code", "Please write your Python code before submitting.", QMessageBox.Warning)
            return

        self.status_label.setText("Evaluating solution...")
        self.feedback_display.clear()
        self.update_button_states()

        prompt = f"""The user was given the following Python exercise:
{self.exercise_prompt}

The user submitted the following Python code:
```python
{self.user_code_editor.toPlainText()}
```

Please evaluate the user's code.
1. State clearly if the code is correct or incorrect for the given exercise.
2. Provide a brief explanation for your decision. If incorrect, explain why and suggest improvements without giving the full correct solution.
3. Format your response clearly.

Your Evaluation:"""

        self.worker_thread = ApiWorker(prompt, False) # No API key passed, it's hardcoded
        self.worker_thread.result_ready.connect(self.handle_api_result)
        self.worker_thread.error_occurred.connect(self.handle_api_error)
        self.worker_thread.finished.connect(self.handle_api_finished)
        self.worker_thread.start()

# Entry point for the application
if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = PythonExerciseApp()
    ex.show()
    sys.exit(app.exec_())
