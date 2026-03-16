from ollama import AsyncClient


async def generate_answer(question: str, system_prompt: str, model: str):
    client = AsyncClient()

    response = await client.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        stream=False,
    )

    return response["message"]["content"]
