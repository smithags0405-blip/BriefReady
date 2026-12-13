from AI.analyzer import analyze_request

request = """
I want a modern shopping website for my clothing business.
Customers should be able to view products and place orders.
The website should be easy to use.
"""

result = analyze_request(request)

print(result)