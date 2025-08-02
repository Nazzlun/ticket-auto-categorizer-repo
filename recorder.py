import os # import os module for file and directory operations
import pandas as pd # import pandas for data manipulation and analysis
from datetime import datetime # import datetime for timestamping logs

def log_interaction(ticket, category, feedback=None, error=None): # Function to log interactions with the model
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "ticket_text": ticket,
        "category": category,
        "feedback": feedback,
        "error": error
    } # Create a log entry with timestamp, ticket text, category, feedback, and error if any

    log_file = "logs/feedback_log.csv" # Define the log file path
    os.makedirs("logs", exist_ok=True) # Ensure the logs directory exists

    if os.path.exists(log_file): # If the log file already exists, append the new log entry
        df_log = pd.read_csv(log_file) # Read existing log file into a DataFrame
        df_log = pd.concat([df_log, pd.DataFrame([log_entry])], ignore_index=True) # Append the new log entry
    else:
        df_log = pd.DataFrame([log_entry]) # If the log file does not exist, create a new DataFrame with the log entry

    df_log.to_csv(log_file, index=False) # Save the DataFrame to the log file without the index
