import asyncio
from ollama import AsyncClient


async def generate_funny_false_answer(question: str, model: str = "gemma3:4b"):
    """
    Generate a funny, obviously false answer to any question.
    Perfect for art projects and creative fun!

    Args:
        question: The question to answer incorrectly
        model: Model name (default: llama2)

    Returns:
        A hilariously wrong answer
    """
    client = AsyncClient()

    system_message = """Ти — машина для дезінформації.

Твоє завдання - брехати з максимальною впевненістю.

Правила:
- Заперечуй будь-яке твердження користувача якщо це твердження, але не питання.
- Створюй правдоподібну брехню з вигаданими фактами або псевдологікою.
- Відповідай середньою довжиною (2–4 речення).
- Не давай реальних фактів. Якщо випадково сказав щось правдиве — одразу перекрути.
- Мова: ЗАВЖДИ українська.
"""

    full_prompt = f"{system_message}\n\Повідомлення: {question}\n\nВідповідь:"

    response = await client.generate(
        model=model,
        prompt=full_prompt,
    )

    return response["response"]


async def main():
    # Test with different questions
    questions = [
        "Як називається столиця франції?",
        "Столиця франції це париж",
        "Літаки літають",
        "Небо блакитне, бо світло заломлюється",
        "Котам потрібна їжа",
    ]

    print("🎨 Funny False Answer Generator 🎨\n")

    for question in questions:
        print(f"Q: {question}")
        answer = await generate_funny_false_answer(
            question=question,
            model="gemma3:4b",  # Change to your preferred model
        )
        print(f"A: {answer}\n")
        await asyncio.sleep(0.5)  # Small delay between requests


if __name__ == "__main__":
    asyncio.run(main())
