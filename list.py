import google.generativeai as genai

genai.configure(api_key="AIzaSyAo8wsfD7Hd9rcM2391rW4T5KE1-4Tqwyc")

for m in genai.list_models():
    print(m.name)
