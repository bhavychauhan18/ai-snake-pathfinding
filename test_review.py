def calculate_average(numbers):
    # Potential zero division issue if list is empty
    return sum(numbers) / len(numbers)
