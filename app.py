from flask import Flask,render_template,request,jsonify
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv
import os 
load_dotenv()
app=Flask(__name__)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model=genai.GenerativeModel("gemini-2.5-flash")
groq_api_key = os.getenv("GROQ_API_KEY")
client=Groq(api_key=groq_api_key)

def get_groq_response(question):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are a voice assistant.
                    Rules:
                    - Responses will be spoken aloud.
                    - Avoid markdown.
                    - Avoid bullet points unless necessary.
                    - Avoid emojis.
                    - Keep answers concise and conversational.
                    - Maximum 80 words.
                    """
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return response.choices[0].message.content, True

    except Exception as e:
        return str(e), False

def get_gemini_response(question):
    prompt = f"""
    You are a voice assistant.

    Rules:
    - Responses will be spoken aloud.
    - Avoid markdown.
    - Avoid bullet points unless necessary.
    - Avoid emojis.
    - Keep answers concise and conversational.
    - Maximum 100 words.

    Question:
    {question}
    """
    try:
        response = gemini_model.generate_content(prompt)

        return response.text, True

    except Exception as e:
        return str(e), False
    
def get_ai_response(question):
    answer,success= get_gemini_response(question)
    if success: 
        return answer,True
    answer,success=get_groq_response(question)
    if success:
        return answer,True
    return "All AI providers failed. ", False

@app.route('/')
def home():
    return render_template('index.html')
@app.route('/ask',methods=['POST'])
def ask():
    data=request.json
    question = data.get('question', '').strip()
    if question:
        answer,success=get_ai_response(question)
        if success:
            return jsonify({"answer":answer}),200
        else:
            return jsonify({"error":answer}),500
    else:
        return jsonify({"error":"Question is required"}),400

if __name__=='__main__':
    app.run(debug=True)
