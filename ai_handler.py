import os

class AIHandler:
    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")
        self.provider = "echo" # Default to echo if no key
        
        if os.environ.get("GEMINI_API_KEY"):
            self.provider = "gemini"
            # import google.generativeai as genai
            # genai.configure(api_key=self.api_key)
            # self.model = genai.GenerativeModel('gemini-1.5-flash')
        
    def get_response(self, user_message):
        if self.provider == "echo":
             return f"AI (Mock): I received '{user_message}'. (Configure API Key to enable real AI)"
        
        try:
            if self.provider == "gemini":
                # response = self.model.generate_content(user_message)
                # return response.text
                return "AI (Gemini Stub): Feature ready, uncomment code when key is valid."
        except Exception as e:
            return f"AI Error: {e}"
            
        return "AI: I am sleeping."
