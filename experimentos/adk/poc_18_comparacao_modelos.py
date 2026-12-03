import os


models = ["gemini-2.0-flash", "gemini-2.0-flash-lite"]
if not os.getenv("GOOGLE_API_KEY"):
    print({"status": "BLOCKED_NO_API_KEY", "models": models, "cota": "não verificada"})
else:
    print({"status": "READY_FOR_CONTROLLED_RUN", "models": models})
