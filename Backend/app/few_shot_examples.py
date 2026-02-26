examples = [
    {
        "input": "List all customers in France with a credit limit over 20000",
        "query": "SELECT * FROM customers WHERE country='France' AND creditLimit > 20000;"
    },
    {
        "input": "Get the highest payment amount",
        "query": "SELECT MAX(amount) FROM payments;"
    }
]
