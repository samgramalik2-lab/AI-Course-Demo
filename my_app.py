import qwen

reply = qwen.client().chat.completions.create(
    model=qwen.model(),
    messages=[{"role": "user", "content": "Give me three names for a coffee shop"}],
    max_tokens=200,
)
print(reply.choices[0].message.content)