class PromptService:
    def build_prompt(self, *, reconstructed_context: str, current_query: str) -> str:
        return f"""
You are an assistant with access to cross-chat memory.
Use the supplied memory only when relevant.
Do not invent facts not present in either the user's message or the memory.

MEMORY CONTEXT:
{reconstructed_context}

CURRENT USER QUERY:
{current_query}

Write a direct, helpful response.
""".strip()


prompt_service = PromptService()
