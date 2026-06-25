from flask import Flask,render_template,request,jsonify,session
import google.generativeai as genai
from groq import Groq
from dotenv import load_dotenv
import os 
import webbrowser
from datetime import datetime
import subprocess
from urllib.parse import quote_plus
load_dotenv()
app=Flask(__name__)
app.secret_key='echo-ai-sc-k'
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model=genai.GenerativeModel("gemini-2.5-flash")
groq_api_key = os.getenv("GROQ_API_KEY")
client=Groq(api_key=groq_api_key)
sites={"youtube":"https://youtube.com",
           "google":"https://google.com",
           "github":"https://github.com",
           "linkedin":"https://linkedin.com"}
apps={
        "calculator":"calc",
        "notepad":"notepad",
        "explorer":"explorer"
    }   
def get_groq_response(question):
    history = session.get('history', [])

    conversation = ""

    for chat in history[-5:]:
        conversation += f"""
            User: {chat['question']}
            Assistant: {chat['answer']}
            """
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    f"""
                    You are Echo AI, a helpful voice assistant.

                    Previous Conversation:
                    {conversation}

                    Current User Question:
                    {question}

                    Answer naturally, Dont use asteriks , dont use markdowns keep it in a simple chat .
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
    history = session.get('history', [])

    conversation = ""

    for chat in history[-5:]:
        conversation += f"""
            User: {chat['question']}
            Assistant: {chat['answer']}
            """

    prompt = f"""
    You are Echo AI, a helpful voice assistant.

    Previous Conversation:
    {conversation}

    Current User Question:
    {question}

    Answer naturally, Dont use asteriks , dont use markdowns keep it in a simple chat .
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
def perform_action(command):
    parts=command.lower().split()
    if not parts:
        return "No commands recived",False
    action=parts[0]
    if action=='open':
        if len(parts)<2:
            return "Which would you want me to open ? ",False
        else:
            target=parts[1]
            if target in apps:
                subprocess.Popen(apps[target])
                return f"Opening {target.title()}....",True
            elif target in sites:
                webbrowser.open(sites[target])
                return f"Opening {target.title()}....",True
            else:
                return f"Sorry, I dont know the application or the website",False
    elif action=="search":
        if len(parts)<2:
            return "What would you like to search for? ", False
        query=quote_plus(" ".join(parts[1:]))
        url=f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching Google for {' '.join(parts[1:])}",True
    return "Unknwown Command",False
@app.route('/')
def home():
    if 'history' not in session:
        session['history']=[]
    return render_template('index.html')
@app.route('/ask',methods=['POST'])
def ask():
    data=request.json
    
    question = data.get('question', '').strip() 
    if not question:
        return jsonify({"error":"Question is required "}),400
    commands=['open','search','time','date','calculator','notepad']
    action=question.lower().split()[0]
    if action in commands:
        answer,success=perform_action(question)
    else:
        answer,success=get_ai_response(question)
    history=session.get('history',[])
    history.append({
        "question":question,
        "answer":answer
    })
    session['history']=history
    if success:
        return jsonify({"answer":answer}),200
    else:
        return jsonify({"error":answer}),500
@app.route('/clear')
def clear():
    session.pop('history',None)
    return 'History cleared'
if __name__=='__main__':
    app.run(debug=True)
