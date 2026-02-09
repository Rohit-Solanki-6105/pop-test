from google import genai

client = genai.Client(api_key="AIzaSyAtSWF4fc-yJsvd7mA7IvixeTVAxc4-iZk")


print("Checking available models for your API Key...")
print("-" * 50)

# The correct attribute is 'supported_actions'
for m in client.models.list():
    print(f"Model: {m.name}")
    print(f"  Actions: {m.supported_actions}")
    print("-" * 50)