import json
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.prompts import SYSTEM_PROMPT

class HTMLGenerator:
    """
    WHY this class exists:
    WeasyPrint needs fully valid HTML+CSS to render a PDF.
    This class is the bridge between a free-form user prompt
    and a structured HTML document the renderer can consume.
    """

    def __init__(self, model: str = "gpt-4o"):
        self.llm = ChatOllama(
    model="gpt-oss:20b-cloud",
    temperature=0.2
)

    def generate(self, prompt: str) -> dict:
        """
        Ask the LLM to produce structured JSON containing HTML.
        Returns parsed dict with keys: action, html, filename, reasoning, etc.
        """
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=prompt),
        ]
        response = self.llm.invoke(messages)

        try:
            # Strip markdown fences if LLM wraps in ```json
            raw = response.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw.strip())
        except json.JSONDecodeError as e:
            return {
                "action": "respond",
                "reasoning": f"JSON parse error: {e}",
                "html": None,
            }