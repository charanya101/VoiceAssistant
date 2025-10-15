Project Title: Voice Assistant

Description:
This project is a basic Voice Assistant that responds to simple voice commands.
It can greet the user, tell the current time and date, and search the web for information.
This project helps beginners learn about speech recognition, user interaction, and error handling in Python.

Features:
- Responds to greetings like “Hello”.
- Tells the current time and date.
- Searches the web for user queries.
- Provides simple predefined responses.
- Handles errors such as unclear speech or network problems.

Key Concepts and Challenges:
1. Speech Recognition:
   Uses the speech_recognition library to recognize spoken words and convert them into text.
2. User Interaction:
   Uses pyttsx3 for text-to-speech to allow natural voice responses.
3. Error Handling:
   Manages microphone input errors, network request issues, and unrecognized commands with fallback responses.

Technologies Used:
- Programming Language: Python
- Libraries:
  - speech_recognition
  - pyttsx3
  - datetime
  - webbrowser

Installation and Setup:
1. Clone the repository or copy the project files.
   git clone https://github.com/charanya101/voice-assistant.git
   cd voice-assistant

2. Install required libraries:
   pip install speechrecognition pyttsx3 pyaudio

   If there is an issue installing pyaudio:
   pip install pipwin
   pipwin install pyaudio

3. Run the project:
   python voice_assistant.py

Example Commands:
Command: “Hello” -> Response: “Hello! How can I help you today?”
Command: “What’s the time?” -> Reads out the current time
Command: “What’s the date?” -> Reads out today’s date
Command: “Search for Python tutorials” -> Opens Google search for “Python tutorials”
Command: “Goodbye” -> Exits the assistant

Future Enhancements:
- Add weather updates using APIs.
- Include reminders or alarms.
- Send emails via voice commands.
- Integrate smart home controls.

Contribution:
You are welcome to improve this project by forking it and submitting pull requests.

Author:
Gayam Charanya
Beginner Python Developer | Exploring AI and Automation
