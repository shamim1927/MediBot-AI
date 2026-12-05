
import ollama

print("Testing MediBot AI connection with Ollama...")

try:
    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "user",
                "content": "Explain diabetes in simple language."
            }
        ]
    )

    print("\nSUCCESS! Python connected to Qwen.")

    print("\nQwen response:")
    print(response["message"]["content"])

except Exception as error:
    print("\nCONNECTION FAILED!")
    print("Error:", error)
    print("Check whether Ollama is running and the model is installed.")
