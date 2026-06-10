def generate_even_squares(limit):
    # Returns a list of squares for all even numbers up to the limit
    return [x**2 for x in range(limit + 1) if x % 2 == 0]

if __name__ == "__main__":
    result = generate_even_squares(20)
    print(f"Squares of even numbers: {result}")