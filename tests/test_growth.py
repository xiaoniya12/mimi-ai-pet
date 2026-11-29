from game.growth import form_for_level, level_for_exp, next_level_progress


def test_level_boundaries():
    assert [level_for_exp(v) for v in (0, 34, 35, 89, 90, 280, 999)] == [1, 1, 2, 2, 3, 5, 5]


def test_progress_and_forms():
    assert next_level_progress(35) == (35, 90, 0.0)
    assert next_level_progress(280)[2] == 1.0
    assert form_for_level(5) == "星光守护者"

