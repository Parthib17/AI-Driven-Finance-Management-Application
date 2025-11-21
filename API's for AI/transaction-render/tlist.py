from flask import Flask, jsonify, request
from PyPDF2 import PdfReader
import re
from groq import Groq

app = Flask(__name__)

groq_client = Groq(api_key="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")

# Function to extract transaction details from the PDF
def extract_transactions(pdf_path):
    reader = PdfReader(pdf_path)
    for page in reader.pages:
        text = page.extract_text()
        transaction = analyze_trends_with_groq(text)
        transactions = transaction.strip("```json")
        transactions1 = transactions.strip("```")
    return transactions1

def analyze_trends_with_groq(data):
    # Prepare the system and user messages for Groq
    system_prompt = """
You are a financial assistant tasked with analyzing spending trends and providing a personalized budget analysis. If provided with transaction data, extract details about each transaction and format the output as a structured JSON response.

**Instructions:**
- Only respond with JSON, nothing extra.
- Parse the provided transaction data and format it as a list of dictionaries, where each dictionary represents a transaction.
- Extract and include the following fields:
  - `date` (e.g., "Jun 24, 2024")
  - `time` (e.g., "04:44 pm")
  - `type` (either "CREDIT" or "DEBIT")
  - `amount` (numeric value following "₹")
  - `details` (description of the transaction)
- Ensure that all amounts are represented in Indian Rupees (INR) without currency symbols.
- Format the response as follows:

{
    "transactions": [
        {
            "date": "Transaction Date",
            "time": "Transaction Time",
            "type": "Transaction Type",
            "amount": "Transaction Amount (in INR)",
            "details": "Transaction Details"
        },
        {
            "date": "Transaction Date",
            "time": "Transaction Time",
            "type": "Transaction Type",
            "amount": "Transaction Amount (in INR)",
            "details": "Transaction Details"
        }
    ],
    "summary": {
        "total_debit": "Total DEBIT amount (in INR)",
        "total_credit": "Total CREDIT amount (in INR)",
        "balance": "Net balance (Credit - Debit, in INR)"
    }
}

- Sum up all "DEBIT" and "CREDIT" transactions separately to calculate the totals for the `summary` section.
- Calculate the `balance` as the difference between total credits and total debits.
- If no valid transaction data is provided, respond with a JSON object explaining the issue.

Use the above format strictly for all responses.
"""

    user_message = f"""
    Data: {data}
    Provide a tabular analysis with columns: date, time, type, amount, details
    """

    try:
        chat_completion1 = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            model="llama-3.1-70b-versatile",
        )

        response_text = chat_completion1.choices[0].message.content
        return str(response_text)
    except Exception as e:
        raise e

@app.route('/extract-transactions', methods=['POST'])
def extract_transactions_api():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty file name"}), 400

    try:
        file.save("temp.pdf")
        transactions = extract_transactions("temp.pdf")
        return jsonify(transactions)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=8080)
