from kit import bar_rows, board, card, cards


def make(n):
    return [card(f"c{i}", ["line"], input_id="card", payload={"i": i}) for i in range(n)]


def test_card_is_a_button_that_sets_one_input():
    html = str(card("T", ["a", ""], input_id="pick", payload={"id": 3}))
    assert "<button" in html and "setInputValue" in html and "pick" in html and ">a<" in html


def test_cards_show_the_first_few_dozen_and_say_how_many_more():
    html = str(cards(make(100)))
    assert html.count('class="kit-card"') == 48 and "and 52 more" in html


def test_short_list_and_a_generator_show_in_full():
    assert str(cards(iter(make(5)))).count('class="kit-card"') == 5
    assert "more" not in str(cards(make(5)))


def test_board_columns_count_and_cut():
    html = str(board([("A", "", make(15)), ("B", "", make(2))], limit=12))
    assert html.count('class="kit-card"') == 14 and "and 3 more" in html


def test_nothing_to_show_says_so_in_one_wording():
    for html in (str(cards([])), str(board([])), str(bar_rows([]))):
        assert "Nothing to show." in html


def test_cards_are_44px_high_on_a_phone():
    from kit import card_grid
    assert "min-height: 44px" in card_grid.CSS
