# 🎫 Ticket Auto-Categorizer
--------------------------------------------------------------------------------------------------------------------
## Overview
This Streamlit app helps users automatically categorize IT-related support tickets either through manual text input or by uploading a CSV file. The app uses the Gemini language model to predict ticket categories and supports user feedback to confirm or reject the predictions. Categorized tickets can be saved and downloaded as CSV files.
--------------------------------------------------------------------------------------------------------------------
## Features
- Manual entry of IT issues with optional additional context.
- Real-time category prediction using the Gemini model.
- Bulk CSV upload with automatic categorization of multiple tickets.
- Interactive feedback for ticket creation confirmation.
- Downloadable CSV files of categorized tickets.
- Session state management for smooth multi-step user interaction.
- Developer diagnostics panel showing model status and session state.
- Custom styled UI for a polished user experience.
--------------------------------------------------------------------------------------------------------------------
## Installation
1. Ensure you have Python 3.8 or higher installed.
2. Install required Python packages:
   ```bash
   pip install streamlit pandas
--------------------------------------------------------------------------------------------------------------------
Ensure the following local modules are available in your project directory:
1. config.py containing the setup_gemini() function to initialize the model.
2. predictor.py containing the predict_category() function to predict categories.
3. recorder.py containing the log_interaction() function for logging.
--------------------------------------------------------------------------------------------------------------------
Run the app:
streamlit run app.py
--------------------------------------------------------------------------------------------------------------------
The app will open in your browser with two tabs:
1. Manual Entry: Type or paste your IT issue description and submit.
2. CSV Upload: Upload a CSV file with a ticket_text column for bulk categorization.

After submitting your issue, the app predicts the category and optionally allows you to provide additional details for better accuracy.
Confirm ticket creation and download the results as CSV.
Use the Clear All button to reset the app state at any time.
--------------------------------------------------------------------------------------------------------------------
CSV File Requirements
The uploaded CSV must contain a column named ticket_text with the issue descriptions.
--------------------------------------------------------------------------------------------------------------------
Session State Keys
The app uses the following session state keys to manage user data and interactions:
1. predicted_category
2. show_feedback
3. show_summary
4. summary_text
5. submitted_yes
6. last_ticket_text
7. last_category
8. no_feedback_acknowledged
9. classified_df
10. transfer_choice_final
11. ticket_input_submitted
12. detailed_input
13. run_id
--------------------------------------------------------------------------------------------------------------------
Customization
1. Adjust the embedded CSS styles in the app script to change the UI appearance.
2. Modify config.py and predictor.py to change model setup or prediction logic.
3. Extend or customize logging behavior in recorder.py.
--------------------------------------------------------------------------------------------------------------------

Author: Ayesha Nazzlun
Date: 2025-08-02

Thank you for using the Ticket Auto-Categorizer!