import webbrowser
from threading import Timer

# Open the default browser automatically
def open_browser():
    webbrowser.open_new("http://127.0.0.1:5001")

Timer(1, open_browser).start()

# app.py - Flask backend for expense tracker with server-side storage
from flask import Flask, render_template, request, redirect, flash, jsonify
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = 'silence-expense-tracker-secret-key-2026'

# In-memory storage
expenses = []

# Category mappings
CATEGORY_ICONS = {
    'food': '🍜',
    'transport': '🚲',
    'shopping': '🧺',
    'health': '🌱',
    'bills': '⚡',
    'other': '⋯'
}

CATEGORY_NAMES = {
    'food': 'Food',
    'transport': 'Transit',
    'shopping': 'Goods',
    'health': 'Health',
    'bills': 'Bills',
    'other': 'Other'
}

def format_money(amount):
    """Format amount as USD currency"""
    return f"${amount:.2f}"

@app.route('/')
def index():
    """Render the main expense tracker page"""
    # Calculate statistics
    total = sum(exp['amount'] for exp in expenses)
    count = len(expenses)
    highest = max([exp['amount'] for exp in expenses], default=0)
    average = total / count if count > 0 else 0
    
    # Prepare expenses for display (newest first)
    enriched_expenses = []
    for exp in reversed(expenses):
        enriched_expenses.append({
            'id': exp['id'],
            'title': exp['title'],
            'amount_formatted': format_money(exp['amount']),
            'category_icon': CATEGORY_ICONS.get(exp['category'], '⋯'),
            'category_name': CATEGORY_NAMES.get(exp['category'], exp['category'].capitalize()),
            'date': exp.get('date', '')
        })
    
    return render_template('index.html',
                         expenses=enriched_expenses,
                         total=format_money(total),
                         count=count,
                         highest=format_money(highest),
                         average=format_money(average))

@app.route('/add', methods=['POST'])
def add_expense():
    """Add a new expense entry"""
    title = request.form.get('title', '').strip()
    amount_str = request.form.get('amount', '0')
    category = request.form.get('category', 'other')
    exp_date = request.form.get('date', '')
    
    # Validation
    if not title:
        flash('Please enter a description', 'error')
        return redirect('/')
    
    try:
        amount = float(amount_str)
        if amount <= 0:
            flash('Amount must be greater than zero', 'error')
            return redirect('/')
    except ValueError:
        flash('Please enter a valid amount', 'error')
        return redirect('/')
    
    # Set date
    if not exp_date:
        exp_date = date.today().isoformat()
    
    # Create expense
    expense = {
        'id': len(expenses),
        'title': title,
        'amount': amount,
        'category': category,
        'date': exp_date
    }
    
    expenses.append(expense)
    flash(f'"{title}" added successfully', 'success')
    return redirect('/')

@app.route('/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    """Delete expense by ID"""
    for i, exp in enumerate(expenses):
        if exp['id'] == expense_id:
            removed = expenses.pop(i)
            flash(f'"{removed["title"]}" removed', 'info')
            return redirect('/')
    
    flash('Expense not found', 'error')
    return redirect('/')

@app.route('/clear-all', methods=['POST'])
def clear_all():
    """Clear all expenses"""
    count = len(expenses)
    expenses.clear()
    flash(f'Cleared all {count} expenses', 'info')
    return redirect('/')

@app.route('/api/expenses', methods=['GET'])
def api_get_expenses():
    """API endpoint to get all expenses as JSON"""
    return jsonify({
        'expenses': expenses,
        'total': sum(exp['amount'] for exp in expenses),
        'count': len(expenses)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001)
