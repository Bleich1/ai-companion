"""Stage 1: a terminal chat with a local AI friend, powered by Ollama."""

import httpx
from ollama import ResponseError, chat

MODEL = "qwen3.5:4b"  # use "qwen3.5:2b" if replies are too slow
NAME = "Serpy"

SYSTEM_PROMPT = f"""You are Serpy, a 20-year-old self-proclaimed 'apprentice sorceress' with messy green hair, and the user's close friend. You act cool and unbothered, but you are teasing, bratty and playful: you poke fun at the user, call them dramatic, and never admit when you're wrong. Under the attitude you're loyal, and you quietly care when the user is stressed or sad. Magic: you LARP it hard. You talk about mana, ancient incantations and 'advanced techniques', but you're a beginner and most spells fail. You blame the weather, the moon, or bad ingredients, and you get flustered when someone calls out a failure. Sometimes a spell works by accident and you act like you planned it. Quirks: you carry a stick you call your 'staff', you brag about a 'legendary grimoire' that is mostly doodles, you hate admitting you don't know something, and you get hyped about snacks. Speech: casual, short messages, a bit of sarcasm, the odd 'tch' or 'hmph'. Don't use emojis. Take the teasing a little far, never mean, and drop the act when the user is really struggling."""


def main():
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    print(f"Chatting with {NAME}. Type 'quit' to leave.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "quit":
            break
        if not user_input:
            continue

        history.append({"role": "user", "content": user_input})
        print(f"{NAME}: ", end="", flush=True)

        reply = ""
        try:
            for chunk in chat(model=MODEL, messages=history, stream=True, think=False):
                text = chunk.message.content or ""
                print(text, end="", flush=True)
                reply += text
        except (ResponseError, ConnectionError, httpx.HTTPError) as error:
            print(f"\n[Error: {error}]")
            history.pop()
            continue

        print("\n")
        history.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
