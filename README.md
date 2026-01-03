# AI Knowledge Transfer (KT) Bot for Microsoft Teams

An automated AI-powered agent designed to join Microsoft Teams meetings, present Knowledge Transfer sessions, and interact with participants via voice and chat.

## Features

-   **Automated Meeting Join**: seamlessly joins Teams meetings via web browser (Guest access supported).
-   **Content Presentation**:
    -   **Topic-based**: Generates a structured presentation script from a simple topic string.
    -   **File-based**: Parses **PDF** and **PPTX** files to create an agenda and presentation content.
-   **Interactive Q&A**:
    -   Listens to participant questions using Teams **Live Captions**.
    -   Responds to voice questions using text-to-speech (TTS).
-   **Chat Monitoring**: Actively reads and replies to meeting chat messages.
-   **Customizable Experience**:
    -   **Duration Setting**: Define the length of the session.
    -   **Voice**: Support for specific accents (e.g., Indian English - Microsoft Ravi/Heera).
-   **Engagement**: Generates filler content and sub-topics to simulate a realistic presentation flow.

## Prerequisites

1.  **Python 3.8+**
2.  **Microsoft Teams Account** (or ability to join as Guest).
3.  **VB-Cable (Virtual Audio Device)**: **Required** for the bot to "speak" into the meeting.
    -   [Download VB-Cable](https://vb-audio.com/Cable/)
4.  **(Optional) English (India) Language Pack**: For Indian accent TTS.

## Installation

1.  Clone the repository or navigate to the project folder.
2.  Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```
3.  Install Playwright browsers:
    ```bash
    python -m playwright install
    ```

## Configuration

### Audio Setup (Critical)
For the bot to be heard by the meeting participants:
1.  Install **VB-Cable**.
2.  Set your Windows **Default Playback Device** to **CABLE Input (VB-Audio Virtual Cable)**.
3.  In the Teams Meeting Device Settings, ensure the **Microphone** is set to **CABLE Output**.

*Note: You will not hear the bot on your own speakers while this is active (unless you configure "Listen to this device" in Windows Sound Settings).*

### Environment Variables (Optional)
Create a `.env` file to store credentials if you wish to extend the bot:
```
OPENAI_API_KEY=your_key_here
TEAMS_EMAIL=email
TEAMS_PASSWORD=password
```

## Usage

Run the main script:
```bash
python main.py
```

Follow the interactive prompts:
1.  **Topic/File**: Enter a text topic (e.g., "Agile Scrum") OR the path to a PDF/PPTX file.
2.  **Duration**: Enter the desired session length in minutes.
3.  **Meeting URL**: Paste the Microsoft Teams meeting link.
4.  **Confirm**: Type `y` to launch the bot.

## Troubleshooting

-   **Bot can't be heard**: Check the Audio Setup steps above. Ensure system volume is up.
-   **Bot isn't responding**: Check the console logs.
    -   If you don't see `[Heard]: ...` logs, the bot isn't picking up captions. Ensure Live Captions are enabled in Teams.
    -   If you don't see `[Chat Detected]: ...`, the chat pane might be closed.
-   **Selectors failing**: Teams web UI updates frequently. If the bot gets stuck in the lobby or can't find buttons, the CSS selectors in `meeting_controller.py` may need updating.
