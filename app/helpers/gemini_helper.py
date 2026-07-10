import os
import google.generativeai as genai 

def generate_study_invite(course, topic, time):
  api_key = os.getenv("GEMINI_API_KEY")

  if not api_key:
    return{
      f"Let's study {course}! "
      f"We'll review {topic} at {time}. "
      "See you there!"
    }
  genai.configure(api_key=api_key)

  model = genai.GenerativeModel("gemini-1.5-flash")

  prompt = f"""

Write a friendly study invitation.

Course: {course}
Topic: {topic}
Time: {time}

Keep it under 60 words.
"""
  response = model.generate_content(prompt)
  return response.text





