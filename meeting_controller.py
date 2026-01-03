import asyncio
from playwright.async_api import async_playwright
from config import Config

class MeetingController:
    def __init__(self, brain):
        self.brain = brain
        self.browser = None
        self.page = None
        self.playwright = None

    async def start(self, meeting_url):
        async with async_playwright() as p:
            self.playwright = p
            # Launch browser with fake media stream to avoid permission prompts
            # and potentially inject audio later
            browser_args = [
                "--use-fake-ui-for-media-stream",
                "--disable-notifications"
            ]
            
            if not Config.HEADLESS:
                self.browser = await p.chromium.launch(headless=False, args=browser_args)
            else:
                self.browser = await p.chromium.launch(headless=True, args=browser_args)
                
            self.page = await self.browser.new_page()
            
            await self.join_meeting(meeting_url)
            
            # Start Presentation
            print("Starting presentation...")
            await self.enable_captions()
            await self.ensure_chat_open()
            
            # Start listeners in background
            asyncio.create_task(self.listen_to_captions())
            asyncio.create_task(self.listen_to_chat())
            
            # Present
            script = self.brain.generate_presentation()
            for line in script:
                await self.speak(line)
                # Pause between lines
                await asyncio.sleep(2)
            
            # Keep the session alive
            print("Presentation finished. Waiting for questions...")
            
            # Wait 10 seconds for questions
            print("Waiting 10s for questions...")
            await asyncio.sleep(10)
            
            # Check if there was any interaction
            # We assume if conversation history has more than just the initial state (or we can track last interaction time)
            # For now, let's check if the brain has processed any user input
            if not self.brain.has_recent_interaction(seconds=10):
                print("No questions detected. Concluding.")
                await self.speak("It seems there are no further questions. Thank you everyone for your time. I will now drop off.")
                # Optional: Leave meeting
                # await self.page.click("button[id='hangup-button']")
                # return
            else:
                print("Interaction detected. Staying online.")

            try:
                # Main loop for monitoring
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("Stopping...")
            finally:
                await self.browser.close()

    async def join_meeting(self, url):
        print(f"Navigating to {url}...")
        await self.page.goto(url)
        
        # 1. Handle "Continue on this browser"
        # Teams usually shows a launcher page first.
        try:
            # Wait for the button. It might be "Continue on this browser" or similar.
            # We look for the button that is NOT "Download app" or "Open Teams".
            # This selector is tricky and might need adjustment based on current Teams UI.
            print("Looking for 'Continue on this browser'...")
            # Common selector for the web join button
            await self.page.click("button[data-tid='joinOnWeb']", timeout=10000)
        except Exception as e:
            print(f"Note: 'Continue on this browser' button not found or timed out. Checking if we are already in pre-join. ({e})")

        # 2. Pre-join screen (Name input and Mic/Cam toggle)
        print("Waiting for pre-join screen...")
        try:
            # Wait for name input
            await self.page.wait_for_selector("input[data-tid='prejoin-display-name-input']", timeout=30000)
            
            # Enter Name
            await self.page.fill("input[data-tid='prejoin-display-name-input']", Config.BOT_NAME)
            print(f"Entered name: {Config.BOT_NAME}")
            
            # Turn off Camera (if on)
            # Toggle button state is usually in 'aria-checked' or similar.
            # For now, we just click it if we find it.
            # Ideally we check state first.
            # toggle_video = await self.page.query_selector("div[data-tid='toggle-video']>button")
            # if toggle_video:
            #     is_on = await toggle_video.get_attribute("aria-pressed")
            #     if is_on == "true":
            #         await toggle_video.click()
            #         print("Turned off video.")

            # Turn off Mic (if on)
            # toggle_mic = await self.page.query_selector("div[data-tid='toggle-mute']>button")
            # if toggle_mic:
            #     is_on = await toggle_mic.get_attribute("aria-pressed")
            #     if is_on == "true":
            #         await toggle_mic.click()
            #         print("Turned off mic.")

        except Exception as e:
            print(f"Error in pre-join: {e}")
            # Take screenshot for debug
            await self.page.screenshot(path="debug_prejoin_error.png")
            return

        # 3. Click Join
        print("Clicking Join...")
        try:
            await self.page.click("button[data-tid='prejoin-join-button']")
        except Exception as e:
            print(f"Error clicking Join: {e}")
            return

        print("Join button clicked. Waiting to enter meeting...")
        # Wait for some element that indicates we are in the meeting
        # e.g., the main toolbar or "People" list
        try:
            await self.page.wait_for_selector("button[id='hangup-button']", timeout=60000)
            print("Successfully joined the meeting!")
        except Exception as e:
            print("Timed out waiting to fully join. Might be in lobby.")
    async def enable_captions(self):
        print("Enabling captions...")
        try:
            # Click "More" (...) button
            # Selector might be 'button[aria-label="More actions"]' or similar
            await self.page.click("button[data-tid='more-options-button']", timeout=5000)
            
            # Click "Language and speech" if it exists (newer Teams) or directly "Turn on live captions"
            # This is tricky as menus change. We'll try to find "Turn on live captions" text.
            await self.page.click("text=Turn on live captions", timeout=5000)
            print("Captions enabled.")
        except Exception as e:
            print(f"Could not enable captions (might be already on or UI changed): {e}")

    async def listen_to_captions(self):
        """
        Continuously scrapes the caption container for new text.
        """
        print("Starting caption listener...")
        last_text = ""
        
        # Check for frames
        frames = self.page.frames
        print(f"Found {len(frames)} frames.")
        
        while True:
            try:
                # We need to search in all frames because Teams might be using iframes
                found_text = None
                
                # 1. Search in main page
                found_text = await self._find_caption_text(self.page)
                
                # 2. If not found, search in frames
                if not found_text:
                    for frame in self.page.frames:
                        if frame == self.page.main_frame:
                            continue
                        text = await self._find_caption_text(frame)
                        if text:
                            found_text = text
                            break
                
                if found_text:
                    current_text = found_text
                    if current_text != last_text:
                        print(f"[Heard]: {current_text}")
                        last_text = current_text
                        # Send to Brain
                        response = self.brain.process_input(current_text, source='audio')
                        if response:
                            await self.speak(response)
                else:
                    # Debug: print that we are scanning but finding nothing (every 10s)
                    # print(".", end="", flush=True)
                    pass
                            
            except Exception as e:
                print(f"Error listening: {e}")
                pass
            
            await asyncio.sleep(0.5)

    async def ensure_chat_open(self):
        print("Ensuring chat pane is open...")
        try:
            # Check if chat pane is visible
            # This is hard to detect reliably without specific selectors.
            # We'll try to click the chat button.
            # Button usually has 'Chat' in aria-label or data-tid='chat-button'
            await self.page.click("button[data-tid='chat-button']", timeout=2000)
            print("Clicked chat button.")
        except:
            print("Chat button not found or already open.")

    async def listen_to_chat(self):
        print("Starting chat listener...")
        last_message_count = 0
        
        while True:
            try:
                # Selector for chat messages in the side pane
                # usually .ui-chat__message__content or [data-tid="chat-message-text"]
                chat_selectors = [
                    "[data-tid='chat-message-text']",
                    ".ui-chat__message__content",
                    "div[role='presentation'] > div[dir='auto']" # Generic text in chat
                ]
                
                all_messages = []
                for selector in chat_selectors:
                    elements = await self.page.query_selector_all(selector)
                    if elements:
                        all_messages = elements
                        break
                
                current_count = len(all_messages)
                if current_count > last_message_count:
                    # New messages detected
                    # Process only the new ones
                    for i in range(last_message_count, current_count):
                        msg_element = all_messages[i]
                        text = await msg_element.inner_text()
                        if text:
                            print(f"[Chat Detected]: {text}")
                            # Ignore bot's own messages (simple check)
                            if "I am your AI presenter" in text or "I have completed" in text:
                                continue
                                
                            response = self.brain.process_input(text, source='chat')
                            if response:
                                await self.send_chat_message(response)
                                
                    last_message_count = current_count
                    
            except Exception as e:
                # print(f"Chat listener error: {e}")
                pass
            
            await asyncio.sleep(1)

    async def _find_caption_text(self, context):
        """
        Helper to find caption text in a given page or frame context.
        """
        potential_selectors = [
            "[data-tid='closed-caption-text']", 
            ".ui-provider-caption",
            "div[class*='ui-chat__message']",
            "div[class*='fui-Flex'] > span", # Very generic
            ".ui-chat__message__content",
            "span[class*='ui-text']" # Broad fallback
        ]
        
        for selector in potential_selectors:
            try:
                elements = await context.query_selector_all(selector)
                if elements:
                    # Look for the last element that has substantial text
                    for el in reversed(elements):
                        text = await el.inner_text()
                        if text and len(text) > 5: # Filter empty/short noise
                            # print(f"[Debug Scan] Found text with {selector}: {text[:20]}...")
                            return text
            except:
                continue
        return None

    async def send_chat_message(self, text):
        print(f"[Chatting]: {text}")
        try:
            # Type message
            # Selector for chat input
            # Usually a contenteditable div
            input_selectors = [
                "div[data-tid='ckeditor-new-message']",
                "div[contenteditable='true'][role='textbox']"
            ]
            
            input_el = None
            for sel in input_selectors:
                try:
                    input_el = await self.page.wait_for_selector(sel, timeout=1000)
                    if input_el:
                        break
                except:
                    continue
            
            if input_el:
                await input_el.fill(text)
                await input_el.press("Enter")
            else:
                print("Could not find chat input box.")
                
        except Exception as e:
            print(f"Error sending chat: {e}")

    async def speak(self, text):
        print(f"[Speaking]: {text}")
        # Use pyttsx3 for TTS
        # This blocks the loop, so run in executor
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self._speak_sync, text)

    def _speak_sync(self, text):
        import pyttsx3
        engine = pyttsx3.init()
        
        # Configure voice - Look for Indian accent
        voices = engine.getProperty('voices')
        target_voice = None
        
        for voice in voices:
            # Common identifiers for Indian voices in Windows
            if "India" in voice.name or "Hindi" in voice.name or "Ravi" in voice.name or "Heera" in voice.name:
                target_voice = voice
                break
        
        if target_voice:
            engine.setProperty('voice', target_voice.id)
            # print(f"Using voice: {target_voice.name}")
        else:
            # Fallback to default but maybe slow down slightly for clarity
            # print("Indian voice not found, using default.")
            pass
            
        engine.setProperty('rate', 150) # Adjust speed
        engine.say(text)
        engine.runAndWait()


