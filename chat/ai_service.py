from groq import AsyncGroq
from config import settings

client = AsyncGroq(api_key=settings.groq_api_key)

async def stream_answer(question: str, chunks: list[str]):
    context = "\n".join(chunks)

    stream = await client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": "Answer based on context only"},
            {"role": "user", "content": f"Context: {context}\nQuestion: {question}"}
        ],
        stream=True
    )

    async for chunk in stream:
        content = chunk.choices[0].delta.content
        if content:
            yield content