# Python Exercise Generator & Evaluator

![PyQt5 Application](screenshot.png) <!-- Placeholder for screenshot -->

A PyQt5-based application that generates Python programming exercises and evaluates user solutions using the OpenRouter API.

## Features

- **Exercise Generation**: Creates intermediate-level Python exercises (CLI or Tkinter GUI)
- **Code Evaluation**: Analyzes user-submitted solutions with AI feedback
- **Threaded Operations**: API calls run in background threads to keep UI responsive
- **Clean Interface**: Organized layout with clear sections for exercise, code, and feedback

## Requirements

- Python 3.7+
- PyQt5
- requests

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/python-exercise-app.git
cd python-exercise-app
```

2. Install dependencies:
```bash
pip install PyQt5 requests
```

## Configuration

1. Get an API key from [OpenRouter](https://openrouter.ai)
2. Replace the placeholder in the code:
```python
# In the ApiWorker class:
OPENROUTER_API_KEY = "YOUR_ACTUAL_API_KEY_HERE"
```

## Usage

```bash
python python_exercise_app.py
```

### Application Workflow:
1. Click **Generate New Exercise** to create a programming challenge
2. Write your solution in the code editor
3. Click **Submit Solution** to get AI-powered feedback
4. Revise your code based on feedback and resubmit

## Code Structure

### Key Components:
- `ApiWorker(QThread)`: Handles API communication in background
- `PythonExerciseApp(QWidget)`: Main application window
- `generate_exercise()`: Creates new programming challenges
- `evaluate_solution()`: Analyzes user-submitted code

### UI Sections:
1. Exercise Display (top)
2. Code Editor (middle)
3. Feedback Display (bottom)

## Limitations

- Requires internet connection for API access
- Evaluation quality depends on OpenRouter model capabilities
- API key is currently hardcoded (consider environment variables for production)

## Contributing

Pull requests are welcome! For major changes, please open an issue first.

## License

[MIT](https://choosealicense.com/licenses/mit/)
