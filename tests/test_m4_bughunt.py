from app import average_rating

def test_empty_list_returns_zero():
    assert average_rating([]) == 0

def test_normal_list_returns_average():
    assert average_rating([4, 5, 3]) == 4.0