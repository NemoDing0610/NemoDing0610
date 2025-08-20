import requests
from bs4 import BeautifulSoup
import csv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# URL of the website to scrape
URL = "https://www.quiverquant.com/congresstrading/"

# Function to fetch and parse the webpage
def get_html(url):
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()  # Raises an HTTPError for bad responses
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return None

# Function to extract trade data
def extract_trade_data(html):
    if not html:
        return []

    soup = BeautifulSoup(html, 'html.parser')
    trades = []

    # Find the table with the recent trades
    table = soup.find('table', class_='table-congress')
    if not table:
        print("Could not find the trades table.")
        return []

    # Find all rows in the table body
    rows = table.find('tbody').find_all('tr')

    for row in rows:
        cols = row.find_all('td')
        if len(cols) >= 5:
            stock_info = cols[0].find_all('span')
            ticker = stock_info[0].text.strip()
            stock_name = stock_info[1].text.strip() if len(stock_info) > 1 else ''

            transaction_info = cols[1].find_all('span')
            transaction_type = transaction_info[0].text.strip()
            amount = transaction_info[1].text.strip() if len(transaction_info) > 1 else ''

            politician_info = cols[2].find_all('span')
            politician_name = politician_info[0].text.strip()

            filed_date = cols[3].text.strip()
            traded_date = cols[4].text.strip()

            trades.append([ticker, stock_name, transaction_type, amount, politician_name, filed_date, traded_date])

    return trades

# Function to send email notification
def send_email(trades):
    # --- Email Configuration ---
    # IMPORTANT: Replace the placeholder values below with your actual email credentials.
    # For services like Gmail, you may need to generate an 'App Password'.
    sender_email = "your_email@example.com"
    receiver_email = "recipient_email@example.com"
    password = "your_app_password"
    smtp_server = "smtp.example.com"  # e.g., 'smtp.gmail.com' for Gmail
    smtp_port = 587  # Standard port for TLS

    # Create the email content
    subject = "Daily Congressional Stock Trades Report"

    # Start of the HTML body
    body_html = """
    <html>
      <head></head>
      <body>
        <p>Here are the latest congressional stock trades:</p>
        <table border="1" cellpadding="5" cellspacing="0">
          <tr>
            <th>Ticker</th>
            <th>Stock Name</th>
            <th>Transaction</th>
            <th>Amount</th>
            <th>Politician</th>
            <th>Filed Date</th>
            <th>Traded Date</th>
          </tr>
    """

    # Add a row for each trade
    for trade in trades:
        body_html += "<tr>" + "".join([f"<td>{item}</td>" for item in trade]) + "</tr>"

    # End of the HTML body
    body_html += """
        </table>
      </body>
    </html>
    """

    # Create a multipart message and set headers
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    # Add HTML body to email
    message.attach(MIMEText(body_html, "html"))

    try:
        # Connect to the SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Secure the connection
        server.login(sender_email, password)
        text = message.as_string()
        server.sendmail(sender_email, receiver_email, text)
        print("Email notification sent successfully.")
    except smtplib.SMTPException as e:
        print(f"Failed to send email: {e}")
    finally:
        if 'server' in locals() and server:
            server.quit()

# Main function
def main():
    html = get_html(URL)
    trades = extract_trade_data(html)

    if trades:
        # Save to a CSV file
        with open('congress_trades.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Ticker', 'Stock Name', 'Transaction', 'Amount', 'Politician', 'Filed Date', 'Traded Date'])
            writer.writerows(trades)
        print("Data successfully scraped and saved to congress_trades.csv")

        # --- Send Email Notification ---
        # NOTE: The following line is commented out by default to prevent errors.
        # To enable email notifications, you must first configure your credentials
        # in the `send_email` function above.
        #
        # send_email(trades)

        print("\nEmail notification is ready to be configured.")
        print("Please edit 'scraper.py' to add your email credentials and uncomment the 'send_email' line in the 'main' function.")

    else:
        print("No trades found or an error occurred.")

if __name__ == "__main__":
    main()
