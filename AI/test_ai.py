from AI.analyzer import analyze_request

request = """
I need an e-commerce website for my clothing business.
Customers should be able to browse products, add products to a cart, and place orders.
The budget is ₹50,000.
The website must be completed by June 30, 2027.
The client will provide product images and descriptions.
The website should use React and PostgreSQL.
Acceptance criteria: customers must be able to successfully place an order.
"""

print("Testing detailed AI analysis...")
print()

result = analyze_request(request)

print(result)