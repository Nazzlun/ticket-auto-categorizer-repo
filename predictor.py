import re
import streamlit as st

def predict_category(model, text):
    prompt = f"""
You're an IT support assistant. Read the ticket and classify it into the most suitable category.
Speak like you're chatting with a colleague.

📌 Return a single friendly sentence like:
"This seems to be a **<Category>** issue. Let me get the right team for you."

🎯 Only use one from this list:

- **Hardware**
- **Software**
- **Network**
- **Email and Communication**
- **Access Management**
- **Security**
- **Cloud Services**
- **Data and Backup**
- **Website / Web App Support**
- **User Support / General Help**
- **Project Requests / Changes**
- **Others**

⚠️ If the ticket is not related to IT or makes no sense in this context (e.g. someone wants to order pizza), classify it as **Others**.

---

Ticket: 
\"\"\"{text}\"\"\"
"""

    try:
        response = model.generate_content(prompt)
        reply = response.text.strip()

        # Debugging: Save full LLM reply for observability
        st.session_state['last_raw_prompt'] = prompt
        st.session_state['last_raw_llm_output'] = reply

        # Extract category
        match = re.search(r"\*\*(.*?)\*\*", reply)
        if match:
            return match.group(1).strip()
        else:
            return f"Error: Could not parse category from response: '{reply}'"
    except Exception as e:
        return f"Error: {str(e)}"
