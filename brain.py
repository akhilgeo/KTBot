import os

class Brain:
    def __init__(self, topic, duration=5, file_path=None):
        self.topic = topic
        self.duration = duration
        self.file_path = file_path
        self.conversation_history = []
        self.last_interaction_time = 0
        
        source_info = f"File: {file_path}" if file_path else f"Topic: {topic}"
        print(f"[Brain] Initialized with {source_info} ({duration} mins)")
        
        # Generate Sub-topics immediately
        self.subtopics = self._generate_subtopics()
        print("\n--- Planned Agenda ---")
        for i, st in enumerate(self.subtopics, 1):
            print(f"{i}. {st}")
        print("----------------------\n")

    def _generate_subtopics(self):
        if self.file_path:
            return self._extract_topics_from_file()
            
        # Mock logic to generate subtopics based on topic
        # In real app, use LLM
        return [
            f"Introduction to {self.topic}",
            f"Core Concepts of {self.topic}",
            f"Benefits and Use Cases",
            f"Implementation Strategies",
            f"Common Pitfalls",
            f"Future Trends in {self.topic}"
        ]

    def _extract_topics_from_file(self):
        import os
        ext = os.path.splitext(self.file_path)[1].lower()
        content = []
        
        try:
            if ext == '.pdf':
                from pypdf import PdfReader
                reader = PdfReader(self.file_path)
                # Extract headers or first lines of pages as "topics"
                # This is a heuristic.
                for i, page in enumerate(reader.pages[:min(5, len(reader.pages))]):
                    text = page.extract_text()
                    if text:
                        lines = text.split('\n')
                        # Take the first non-empty line as a topic
                        for line in lines:
                            if len(line.strip()) > 5:
                                content.append(line.strip())
                                break
            elif ext == '.pptx':
                from pptx import Presentation
                prs = Presentation(self.file_path)
                for slide in prs.slides:
                    if slide.shapes.title:
                        content.append(slide.shapes.title.text)
        except Exception as e:
            print(f"Error reading file: {e}")
            return ["Error reading file content"]
            
        if not content:
            return ["Overview of Document"]
            
        return content[:10] # Limit to 10 topics

    def has_recent_interaction(self, seconds=10):
        import time
        return (time.time() - self.last_interaction_time) < seconds

    def process_input(self, text, source='audio'):
        """
        Decides if the input requires a response.
        """
        import time
        print(f"[Brain] Processing {source}: {text}")
        self.conversation_history.append({"role": "user", "content": text})
        self.last_interaction_time = time.time()
        
        # Simple keyword detection for demo purposes
        # In real app, use LLM to classify intent
        if "?" in text or "question" in text.lower() or "bot" in text.lower():
            return self.generate_response(text)
        
        return None

    def generate_presentation(self):
        """
        Generates the detailed presentation script based on the topic and duration.
        """
        script = []
        
        if self.file_path:
            script.append(f"Hello everyone. I am your AI presenter today.")
            script.append(f"I will be presenting the content from the document: {os.path.basename(self.file_path)}.")
        else:
            script.append(f"Hello everyone. I am your AI presenter today.")
            script.append(f"We have a {self.duration} minute session scheduled to discuss {self.topic}.")
            
        script.append("Here is the agenda for today:")
        for st in self.subtopics:
            script.append(f"- {st}")
            
        script.append("Let's dive in.")
        
        if self.file_path:
            # If file based, we iterate through extracted topics (slides/pages)
            for st in self.subtopics:
                script.append(f"Covering: {st}")
                # In a real implementation, we would extract the body text for this section
                script.append(f"This section covers the details regarding {st}.")
                script.append("Key takeaways include understanding the scope and impact.")
        else:
            for st in self.subtopics:
                script.append(f"Moving on to {st}.")
                # Add detailed filler content
                script.append(f"{st} is fundamental because it provides the framework for understanding the entire system.")
                script.append(f"When we look at {st} in depth, we see that it drives efficiency and scalability.")
                script.append("For example, in a real-world scenario, this would reduce overhead by 20%.")
                script.append("It is important to note that this requires careful planning.")
            
        script.append("I have completed the detailed walkthrough of all topics.")
        script.append("I am now listening for any questions. Please feel free to ask or type in the chat.")
        
        return script

    def generate_response(self, question):
        """
        Generates a response to a question using LLM.
        """
        # Mock response
        response = f"That is a great question about {self.topic}. Based on my knowledge base, the answer involves understanding the core principles we just discussed."
        self.conversation_history.append({"role": "assistant", "content": response})
        return response
