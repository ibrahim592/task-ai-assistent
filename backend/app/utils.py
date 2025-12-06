from openai import OpenAI
import os
from datetime import datetime, timedelta
import json
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
api_key = os.getenv("OPENAI_API_KEY")
EMAIL_SENDER = os.getenv("EMAIL_SENDER")      # Your Gmail
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")  # Your App Password
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")  # Where to send alerts

client = OpenAI(api_key=api_key)

def parse_intent(command: str):
    """
    Uses AI to parse the command. 
    Switched to gpt-3.5-turbo for better reliability on free accounts.
    """
    now = datetime.now().isoformat()
    
    prompt = f"""
    Current Time: {now}
    User Command: "{command}"
    
    Instructions:
    1. Extract a clear Task Title.
    2. Calculate the Deadline based on the command.
    3. Return JSON ONLY: {{"title": "string", "deadline": "ISO string"}}
    """

    try:
        print(f"🧠 AI Thinking: {command}")
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",  # <--- CHANGED TO 3.5 FOR RELIABILITY
            messages=[{"role": "system", "content": prompt}],
            temperature=0
        )
        
        raw_content = response.choices[0].message.content
        print(f"✅ AI Raw Reply: {raw_content}")

        # Clean up if AI adds markdown backticks (Common error)
        clean_content = raw_content.replace("```json", "").replace("```", "").strip()
        
        return json.loads(clean_content)

    except Exception as e:
        print(f"❌ AI ERROR: {e}")
        # Detailed Fallback
        return {
            "title": f"Manual: {command}", 
            "deadline": (datetime.now() + timedelta(hours=1)).isoformat()
        }

def send_nudge(task_title: str):
    """
    Sends a REAL Email when the task is due.
    """
    print(f"🔔 TRIGGERING NOTIFICATION FOR: {task_title}")
    
    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print("⚠️ No Email credentials found in .env. Skipping email.")
        return

    try:
        msg = MIMEText(f"Hey! You asked NudgeAI to remind you to: \n\n👉 {task_title}\n\nIt's time to get it done!")
        msg['Subject'] = f"🔔 Nudge: {task_title}"
        msg['From'] = EMAIL_SENDER
        msg['To'] = EMAIL_RECEIVER

        # Connect to Gmail Server
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp_server:
            smtp_server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp_server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
        
        print("✅ EMAIL SENT SUCCESSFULLY!")
    except Exception as e:
        print(f"❌ EMAIL FAILED: {e}")