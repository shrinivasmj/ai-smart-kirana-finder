import os


class GroqServiceError(Exception):
    pass


def chat_completion(api_key, model, system_prompt, context_json, user_message):
    if not api_key:
        raise GroqServiceError("Groq API key is not configured")

    try:
        from groq import Groq
        import groq
    except ImportError as exc:
        raise GroqServiceError("The Groq client package is not installed") from exc

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        "Current search result context (JSON):\n"
                        f"{context_json}\n\n"
                        f"User question: {user_message}"
                    ),
                },
            ],
            temperature=0.2,
            max_tokens=300,
        )
        answer = response.choices[0].message.content
        if not answer or not answer.strip():
            raise GroqServiceError("The AI service returned an empty response")
        return answer.strip()
    except GroqServiceError:
        raise
    except Exception as exc:
        status_code = getattr(exc, "status_code", None)
        if status_code == 429:
            raise GroqServiceError("The AI service is temporarily rate limited") from exc
        if status_code in (401, 403):
            raise GroqServiceError("The AI service rejected the configured credentials") from exc
        if status_code == 404:
            raise GroqServiceError(
                "The configured Groq model is not available. Check GROQ_MODEL in .env."
            ) from exc
        if status_code == 400:
            raise GroqServiceError(
                "Groq rejected the chat request. Check the configured model and request."
            ) from exc
        raise GroqServiceError("The AI service is temporarily unavailable") from exc
