from flask import Flask, render_template, request, redirect, url_for
import firebase_admin
from firebase_admin import credentials, db

# Initialize Firebase
cred = credentials.Certificate(r"/Users/prem.kumar/Documents/Website Development/Flask Apps/Pick the Winner/firebase_credentials.json")  # Path to your service account JSON file
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://pick-a-winner-26689-default-rtdb.firebaseio.com'  # Replace with your Firebase Realtime Database URL
})

app = Flask(__name__)
@app.route('/')
def index():
    return render_template('index.html', message='')

@app.route('/submit', methods=['POST'])
def submit():
    try:
        # Retrieve form data
        name = request.form.get('name')
        phone = request.form.get('phone')
        total_items = request.form.get('total_items')
        total_amount = request.form.get('total_amount')
        date = request.form.get('date')

        # Validation
        if not name or not phone or not total_items or not total_amount or not date:
            return render_template('index.html', message="All fields are required!")

        # Convert to appropriate data types
        total_items = int(total_items)
        total_amount = float(total_amount)

        # Push data to Firebase
        ref = db.reference('customers')
        ref.push({
            'name': name,
            'phone': phone,
            'total_items': total_items,
            'total_amount': total_amount,
            'date': date
        })

        return render_template('index.html', message="Details submitted successfully!")
    except ValueError as ve:
        return render_template('index.html', message=f"Invalid input: {ve}")
    except Exception as e:
        return render_template('index.html', message=f"An error occurred: {e}")

@app.route('/winner')
def winner_page():
    return render_template('date_selection.html')

@app.route('/winner_by_date', methods=['POST'])
def winner_by_date():
    try:
        # Get the selected date
        selected_date = request.form.get('date')
        if not selected_date:
            return render_template('date_selection.html', message="Please select a date!")

        # Retrieve all customer data for the given date
        ref = db.reference('customers')
        customers = ref.get()

        if not customers:
            return render_template('winner.html', winners=[], message="No data found for the selected date!")

        # Filter customers by date
        filtered_customers = [c for c in customers.values() if c['date'] == selected_date]
        if not filtered_customers:
            return render_template('winner.html', winners=[], message="No data found for the selected date!")

        # Find the highest purchase amount
        max_amount = max(c['total_amount'] for c in filtered_customers)

        # Get all customers with the highest purchase amount
        winners = [c for c in filtered_customers if c['total_amount'] == max_amount]

        return render_template('winner.html', winners=winners, message="")
    except Exception as e:
        return render_template('winner.html', winners=[], message=f"An error occurred: {e}")

if __name__ == '__main__':
    app.run(debug=True)