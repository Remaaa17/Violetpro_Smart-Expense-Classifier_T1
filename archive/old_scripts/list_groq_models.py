from groq import Groq

# Initialize Groq client
client = Groq(api_key="your_groq_api_key_here")

print("="*80)
print("AVAILABLE GROQ MODELS")
print("="*80)
print()

try:
    # List available models
    models = client.models.list()
    
    print(f"Total models available: {len(models.data)}\n")
    
    for model in models.data:
        print(f"Model ID: {model.id}")
        print(f"  Owned by: {model.owned_by}")
        print(f"  Created: {model.created}")
        print()
        
except Exception as e:
    print(f"Error: {str(e)}")
