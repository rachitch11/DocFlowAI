from typing import Any, Dict


class GroqService:
    """
    Stub service for Groq LLM calls.
    Later you'll implement calls to Groq's chat/vision APIs here.
    """

    async def extract_structured_data(
        self, file_bytes: bytes, instruction: str
    ) -> Dict[str, Any]:
        # TODO: implement Groq API call
        return {"status": "not_implemented", "message": "Groq integration pending"}
