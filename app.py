import streamlit as st # Streamlit app for ticket categorization
import pandas as pd # Data handling
from config import setup_gemini # Model setup
from predictor import predict_category # Prediction function
from recorder import log_interaction # Interaction logging
from datetime import datetime # For generating unique ticket IDs
import random # For generating random run IDs




# Custom CSS for styling for the UI
st.markdown("""
<style>
/* Base Styling - System Fonts */
html, body, .main, .block-container {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, "Helvetica Neue", sans-serif;
    background-color: #FAF0E6 !important;
    color: #1F2937;
    padding: 10;
    margin: 10;
}

/* Widget Inputs */
.stTextInput input, .stTextArea textarea, .stFileUploader, .stSelectbox, .stRadio, .stButton > button {
    background-color: #FFF5EE !important;
    border: 1px solid #E0E0E0 !important;
    border-radius: 10px !important;
    padding: 10px 12px !important;
    font-size: 16px !important;
    color: #2D2D2D !important;
}

.stTextInput, .stTextArea, .stFileUploader {
    margin-bottom: 10px !important;
}

/* Make ALL buttons blue including inside forms */
.stButton > button,
div.stForm button {
    background-color: #1D4ED8 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 10px 18px !important;
    transition: background-color 0.3s ease;
}

.stButton > button:hover,
div.stForm button:hover {
    background-color: #2563EB !important;
}

/* Headings */
h1, h2, h3, h4 {
    font-weight: 700 !important;
    color: #111827 !important;
    margin-bottom: 0.5rem !important;
}
h1 {
    font-size: 2.25rem !important;
}
h2 {
    font-size: 1.75rem !important;
}
h3 {
    font-size: 1.35rem !important;
}
h4 {
    font-size: 1.1rem !important;
}

/* Markdown paragraphs */
.stMarkdown p, .markdown-text-container p {
    font-size: 15px;
    line-height: 1.7;
    margin-bottom: 1rem;
}

/* Divider and Expander spacing */
hr {
    margin-top: 2rem;
    margin-bottom: 2rem;
}
details {
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

/* Custom placeholder text styling for {{}} */
.placeholder-text {
    font-family: 'Courier New', Courier, monospace !important;
    background-color: #f0f0f0;
    color: #d6336c;
    padding: 2px 6px;
    border-radius: 5px;
    font-weight: 600;
    font-size: 1.1em;
    user-select: all;
}
</style>
""", unsafe_allow_html=True) # Custom CSS for styling the Streamlit app




# App Setup and set title
st.set_page_config(page_title="Ticket Categorizer", layout="wide") # Set page title and layout
st.title("🎫 Ticket Auto-Categorizer") 
st.subheader("Hi there! Need help with an IT issue?")
st.markdown("Enter your IT-related issue manually or upload a CSV. We will categorize them for you!")




# Model Setup
try:
    model = setup_gemini() # Initialize the Gemini model
except ValueError as e:
    st.error(str(e)) # Show error if model fails to load
    st.stop() # Stop execution if model is unavailable




# Initialize State
for key in [
    'predicted_category', 'show_feedback', 'show_summary', 'summary_text',
    'submitted_yes', 'last_ticket_text', 'last_category', 'no_feedback_acknowledged',
    'classified_df', 'transfer_choice_final', 'ticket_input_submitted', 'detailed_input' 
]: 
    # Initialize session state variables
    if key not in st.session_state:
        st.session_state[key] = "" if key in ['predicted_category', 'last_ticket_text', 'last_category', 'summary_text', 'detailed_input'] else False
        if key == 'classified_df':
            st.session_state[key] = pd.DataFrame() # Empty DataFrame for bulk uploads




# Tabs for Manual Entry and CSV Upload
tab1, tab2 = st.tabs(["🔤 Manual Entry", "⬆️ CSV Upload"])



# Case 01
# === Manual Ticket Entry Tab ===
with tab1:
    st.subheader("🔤 Describe Your Issue")
    ticket_input = st.text_area("👤 You:", key=f"ticket_input_{st.session_state.get('run_id', 0)}")


    # When user submits the issue
    if st.button("📝 Submit Issue", key="initial_submit_button"): # 
        if ticket_input.strip(): # Check if input is not empty
            with st.spinner("Processing..."): # Show loading spinner
                category = predict_category(model, ticket_input) # Get predicted category
            # Wrap predicted category in placeholder-text span
            category_html = f'<span class="placeholder-text">{category}</span>'
            # Save values to session state
            st.session_state['predicted_category'] = category_html
            st.session_state['last_ticket_text'] = ticket_input
            st.session_state['ticket_input_submitted'] = True
        else:
            st.warning("💬 Please describe your issue so I can help categorize it.")

# Show additional prompt after the first submission
if st.session_state.get('ticket_input_submitted') and st.session_state['predicted_category']:
    st.markdown("---")
    st.subheader("✏️ Provide More Context")

    # Use predicted_category as HTML with placeholder styling
    st.markdown(
        f"This is optional.\n\nBased on the information provided, this seems to be a **{st.session_state['predicted_category']}**-related issue. Kindly provide further details so we can better understand and address your concern.",
        unsafe_allow_html=True
    )
    # Ask for more information
    st.session_state['detailed_input'] = st.text_area("Additional Details:", key="detailed_text_area", height=100)

    # Button to submit detailed info
    if st.button("📂 Categorize", key="final_categorize_button"):
        full_text = f"{st.session_state['last_ticket_text']}\n\nAdditional Details: {st.session_state['detailed_input']}"
        with st.spinner("Categorizing..."):
            category = predict_category(model, full_text)

        # Handle errors
        if "Error:" in category:
            st.session_state.update({
                'predicted_category': None,
                'show_feedback': False,
                'show_summary': True,
                'summary_text': f"❗ **Oops!** Something went wrong: {category}"
            })
            log_interaction(full_text, None, error=category)

        # If prediction is too general
        elif category.lower().strip() in ["other", "others", "miscellaneous"]:
            # Wrap category in styled span
            category_html = f'<span class="placeholder-text">{category}</span>'
            
            st.session_state.update({
                'summary_text': (
                    f"<strong>Issue:</strong> {full_text}<br>"
                    f"<strong>Predicted Category:</strong> {category_html}<br>"
                ),
                'show_feedback': False,
                'show_summary': True
            })
            st.warning("⚠️ It appears this issue falls outside the scope of our current support capabilities.")
            log_interaction(full_text, category, feedback="Rejected - Out of Scope")

        # Successful prediction
        else:
            category_html = f'<span class="placeholder-text">{category}</span>'
            st.session_state.update({
                'predicted_category': category_html,
                'summary_text': (
                    f"<p><strong>Issue:</strong> {st.session_state['last_ticket_text']}</p>"
                    f"<p><strong>Additional Details:</strong> {st.session_state['detailed_input']}</p>"
                    f"<p><strong>Predicted Category:</strong> "
                    f"<span style='color:#1D4ED8; background:#E0F2FE; padding:2px 6px; border-radius:6px; font-weight:600;'>{category_html}</span></p>"
                ),
                'show_feedback': True,
                'show_summary': True
            })
            log_interaction(full_text, category)





# Case 02
# === CSV Upload Tab ===
with tab2:
    uploaded_file = st.file_uploader("To proceed, please upload a CSV file that contains a column labeled **`ticket_text`**, as this column is essential for extracting the issue descriptions which will be used for accurate categorization and processing.", type="csv")
    if uploaded_file: # Check if a file is uploaded
        try:
            df = pd.read_csv(uploaded_file)
            if 'ticket_text' not in df.columns:
                st.error("❌ CSV must contain a column named `ticket_text`.")
            else:
                st.dataframe(df.head()) # Show preview
                if st.button("📂 Bulk Categorize"):
                    with st.spinner("Categorizing tickets..."):

                        # Apply categorization to each row
                        def classify(text):
                            cat = predict_category(model, text)
                            log_interaction(text, cat)
                            return cat
                        df['category'] = df['ticket_text'].apply(classify)

                        # Create a unique ticket ID for each row
                        df['ticket_id'] = df.apply(lambda _: f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S%f')}", axis=1)
                    st.session_state['classified_df'] = df
        except Exception as e:
            st.error(f"❌ Failed to read file: {str(e)}")





# For Both Cases
# === Ticket Summary & Feedback ===
if st.session_state.get('show_summary'):
    st.markdown("---")
    with st.container():
        st.markdown(f"""
        <div style="
            background-color: #FFF5EE;
            border: 1px solid #ddd;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        ">
            <h3 style="margin-top: 0;">Submitted Information (Your Issue Summary)</h3>
            <div style="font-size: 15px; line-height: 1.6;">
                {st.session_state['summary_text']}
            </div>
        </div>
        """, unsafe_allow_html=True) # Display summary text

if st.session_state.get('show_feedback'): # Show feedback
    with st.form("final_feedback_form"):
        feedback = st.radio(
            "Would you like me to create this ticket for you?",
            ["✅ Yes, please!", "❌ No, not right now."],
            horizontal=True
        )
        if st.form_submit_button("Confirm"):
            
            # Strip HTML tags when logging feedback for clean text (optional)
            import re
            def strip_html(text):
                return re.sub('<[^<]+?>', '', text)
            last_cat_clean = strip_html(st.session_state['predicted_category'])
            log_interaction(
                st.session_state['last_ticket_text'],
                last_cat_clean,
                feedback=feedback
            ) # Log interaction with feedback

            if feedback == "✅ Yes, please!":
                st.session_state.update({
                    'last_category': last_cat_clean,
                    'submitted_yes': True
                })
                st.rerun() # Rerun to show ticket created confirmation
            else:
                st.session_state['no_feedback_acknowledged'] = True
                st.info("👍 Acknowledged. Should you require any further assistance or wish to proceed at a later time, please don't hesitate to reach out. I will be available to support you whenever you need.")
                for key in ['show_feedback', 'predicted_category', 'show_summary', 'summary_text']: # Clear session state
                    st.session_state[key] = False # Reset feedback-related states





# For Both Cases
# === Ticket Created Confirmation ===
if st.session_state.get('submitted_yes'):
    import re
    def wrap_placeholder(text):
        # Avoid double-wrapping
        if "{{" in text and "}}" in text:
            return text
        return f'<span class="placeholder-text">{text}</span>' # Wrap text in styled span

    st.markdown("---") # Horizontal rule for separation

    ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d%H%M%S')}" # Generate unique ticket ID
    ticket_id_html = wrap_placeholder(ticket_id) # Wrap ticket ID in styled span

    # Wrap the last_category in the styled span safely
    category_html = wrap_placeholder(st.session_state['last_category'])

    # Create a DataFrame for the ticket
    result_df = pd.DataFrame([{ 
        "ticket_id": ticket_id,
        "ticket_text": st.session_state['last_ticket_text'],
        "category": st.session_state['last_category'] 
    }])

    # Save the ticket to the classified DataFrame
    with st.container(): # Create a container for the ticket
        st.markdown(f"""
        <div style="
            background-color: #FFF5EE;
            border: 1px solid #FFF5EE;
            border-radius: 12px;
            padding: 20px;
            margin-top: 10px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        ">
            <h3 style="margin-top: 0;">📩 Ticket Created</h3>
            <p><strong>Ticket ID:</strong> {ticket_id_html}</p>
            <p><strong>Category:</strong> {category_html}</p>
            
        </div>
        """, unsafe_allow_html=True) # Display ticket creation confirmation with styled HTML

        st.success("✅ Our team will follow up with you promptly. You can download the CSV file for your documentation and future reference.")

    st.markdown("<br>", unsafe_allow_html=True) # Add a line break for spacing

    st.download_button("⬇️ Download Ticket (CSV)", result_df.to_csv(index=False), file_name=f"{ticket_id}.csv") # Download button for the created ticket

    for key in ['submitted_yes', 'show_feedback', 'show_summary', 'predicted_category', 'summary_text']: # Reset session state for next interaction
        st.session_state[key] = "" if isinstance(st.session_state[key], str) else False # Reset feedback-related states

# === Bulk Results Display ===
if not st.session_state['classified_df'].empty: # Check if there are any classified tickets
    st.markdown("---") # Horizontal rule for separation
    st.subheader("📩 Generated Tickets")
    st.dataframe(st.session_state['classified_df'][['ticket_id', 'ticket_text', 'category']]) # Display classified tickets in a table
    
    with st.form("transfer_form"): # Create a form for transferring tickets to the next stage
        choice = st.radio("Would you like to proceed with submitting these tickets to the support team for further review and resolution? Please confirm your choice to ensure we handle your requests appropriately.", ["✅ Yes", "❌ No"], horizontal=True)
        if st.form_submit_button("Confirm"): # Submit button for transferring tickets
            st.session_state['transfer_choice_final'] = choice

    if st.session_state['transfer_choice_final'] == "✅ Yes": # Check if user chose to transfer tickets
        st.success("✅ The tickets have been successfully submitted to our support team. For your convenience and future reference, you may download the CSV file containing all the ticket details to maintain a record of your submissions.")
        st.download_button("⬇️ Download All Tickets", st.session_state['classified_df'].to_csv(index=False), file_name="confirmed_tickets.csv")
    elif st.session_state['transfer_choice_final'] == "❌ No":
        st.info("👍 Thank you for your response. You may choose to proceed with this action at a later time at your convenience. Should you need any assistance in the future, we remain available to support you.") # Display a message if user chose not to transfer tickets


# === Monitoring Panel Divider ===
st.markdown("---")




# === Monitoring Panel ===
with st.expander("🧠 LLM Monitoring & Memory Environment"): # Create an expander for the monitoring panel
    st.markdown("#### Model Runtime Info")
    st.markdown(f"- **Model:** Gemini-Pro")
    st.markdown(f"- **Last Prediction:** {st.session_state.get('predicted_category') or 'N/A'}")
    st.markdown(f"- **Ticket Submitted:** `{st.session_state.get('ticket_input_submitted')}`")
    st.markdown(f"- **Memory Active:** `{ 'Yes' if st.session_state.get('last_ticket_text') else 'No' }`")
    st.markdown("#### Notes")
    st.markdown("- This is a developer diagnostics panel.")
    if st.checkbox("🛠️ Show Session State"): # Display session state if checkbox is checked
        st.json(st.session_state)




# Add a reset flag in session state if it doesn't exist
if 'reset_inputs' not in st.session_state:
    st.session_state['reset_inputs'] = False

# Clear session state and set reset flag when Clear All button is clicked
if st.button("🧹 Clear All"):
    for key in [
        'predicted_category', 'show_feedback', 'show_summary', 'summary_text',
        'submitted_yes', 'last_ticket_text', 'last_category', 'no_feedback_acknowledged',
        'classified_df', 'transfer_choice_final', 'ticket_input_submitted', 'detailed_input'
    ]:
        if key in st.session_state:
            del st.session_state[key]
    st.session_state['reset_inputs'] = True
    st.rerun()

# Before rendering the text areas, check reset flag and clear keys accordingly
if st.session_state.get('reset_inputs'):
    st.session_state['run_id'] = st.session_state.get('run_id', 0) + 1  # Increment run_id to force new widget keys
    st.session_state['reset_inputs'] = False  # Reset the flag
    st.rerun()  # Rerun so new widgets with new keys get instantiated