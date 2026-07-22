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

  model = genai.GenerativeModel("gemini-2.5-flash")

  prompt = f"""

Write a friendly study invitation.

Course: {course}
Topic: {topic}
Time: {time}

Keep it under 60 words.
"""
  response = model.generate_content(prompt)
  return response.text







def generate_help_questions(topic, course=""):
    fallback = [
        f"What are the main ideas behind {topic}?",
        f"Can you walk through an example problem on {topic}?",
        f"What's a common mistake students make with {topic}?",
        f"How would you explain {topic} to a classmate?",
        f"How does {topic} connect to the rest of {course or 'the course'}?",
    ]
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return fallback
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        prompt = f"""
You are a study helper. Make 5 short practice questions a student can work
through to understand the topic. Return a plain numbered list, nothing else.
Course: {course}
Topic: {topic}
"""
        response = model.generate_content(prompt)
        lines = [line.strip() for line in response.text.split("\n") if line.strip()]
        return lines or fallback
    except Exception as e:
        print("gemini help failed:", e)
        return fallback
