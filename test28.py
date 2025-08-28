from flask import Flask, request, render_template_string, session, redirect, url_for

app = Flask(__name__)
app.secret_key = 'secret-key'

users = {"admin": "password123"}
products = ["Laptop", "Smartphone", "Headphones", "Camera", "Smartwatch"]

# Bootstrap CSS via CDN
bootstrap_css = '''
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
'''

login_html = bootstrap_css + '''
<div class="container mt-5" style="max-width: 400px;">
  <h2 class="mb-4">Login</h2>
  <form method="POST">
    <div class="mb-3">
      <label for="username" class="form-label">Username</label>
      <input type="text" class="form-control" id="username" name="username" required>
    </div>
    <div class="mb-3">
      <label for="password" class="form-label">Password</label>
      <input type="password" class="form-control" id="password" name="password" required>
    </div>
    <button class="btn btn-primary" type="submit">Login</button>
    {% if error %}
    <div class="alert alert-danger mt-3">{{ error }}</div>
    {% endif %}
  </form>
</div>
'''

home_html = bootstrap_css + '''
<div class="container mt-5">
  <h2>Welcome {{ username }}!</h2>
  <form method="POST" action="{{ url_for('search') }}" class="my-4">
    <div class="input-group">
      <input type="text" name="search_query" class="form-control" placeholder="Search Product" required>
      <button type="submit" class="btn btn-outline-primary">Search</button>
    </div>
  </form>
  
  <h5>Search Results:</h5>
  {% if search_results %}
    <ul class="list-group mb-4">
    {% for p in search_results %}
      <li class="list-group-item">{{ p }}</li>
    {% endfor %}
    </ul>
  {% else %}
    <p><em>No results found or no search done yet.</em></p>
  {% endif %}

  <a href="{{ url_for('payment') }}" class="btn btn-success me-2">Proceed to Payment</a>
  <a href="{{ url_for('logout') }}" class="btn btn-danger">Logout</a>
</div>
'''

payment_html = bootstrap_css + '''
<div class="container mt-5" style="max-width: 400px;">
  <h2>Payment Page</h2>
  <form method="POST">
    <div class="mb-3">
      <label for="card_number" class="form-label">Card Number</label>
      <input type="text" class="form-control" id="card_number" name="card_number" required>
    </div>
    <div class="mb-3">
      <label for="expiry" class="form-label">Expiry Date (MM/YY)</label>
      <input type="text" class="form-control" id="expiry" name="expiry" placeholder="MM/YY" required>
    </div>
    <div class="mb-3">
      <label for="cvv" class="form-label">CVV</label>
      <input type="password" class="form-control" id="cvv" name="cvv" required>
    </div>
    <button type="submit" class="btn btn-primary">Pay</button>
  </form>
  <a href="{{ url_for('home') }}" class="btn btn-link mt-3">Back to Home</a>
</div>
'''

confirmation_html = bootstrap_css + '''
<div class="container mt-5 text-center">
  <h2 class="text-success">Payment Successful!</h2>
  <p>Thank you for your purchase.</p>
  <a href="{{ url_for('home') }}" class="btn btn-primary">Back to Home</a>
</div>
'''

def log_to_file(content):
    with open("user_activity_log.txt", "a") as f:
        f.write(content + "\n")

@app.route('/', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('home'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in users and users[username] == password:
            session['username'] = username
            log_to_file(f"Login - Username: {username}")
            return redirect(url_for('home'))
        else:
            error = "Invalid login"
    return render_template_string(login_html, error=error)

@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'username' not in session:
        return redirect(url_for('login'))
    search_results = []
    if request.method == 'POST':
        search_query = request.form.get('search_query')
        search_results = [p for p in products if search_query.lower() in p.lower()]
        log_to_file(f"Product Search by {session['username']}: {search_query}")
    return render_template_string(home_html, username=session['username'], search_results=search_results)

@app.route('/search', methods=['POST'])
def search():
    return home()

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        card_number = request.form.get('card_number')
        expiry = request.form.get('expiry')
        cvv = request.form.get('cvv')
        log_to_file(f"Payment by {session['username']}: Card={card_number}, Expiry={expiry}, CVV={cvv}")
        return render_template_string(confirmation_html)
    return render_template_string(payment_html)

@app.route('/logout')
def logout():
    username = session.pop('username', None)
    log_to_file(f"Logout - Username: {username}")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
