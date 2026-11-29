from game.pet import PetState


def test_real_interactions_change_bounded_state():
    pet = PetState(exp=32, energy=10, happiness=99)
    pet.touch()
    assert pet.level == 2 and pet.happiness == 100 and pet.mood == "happy"
    old_exp = pet.exp
    pet.play()
    assert pet.exp == old_exp and pet.mood == "sleepy"
    pet.feed()
    pet.play()
    assert pet.exp > old_exp and pet.energy >= 0


def test_chat_numbers_are_deterministic():
    pet = PetState()
    pet.apply_chat("excited", 1.0, "太棒啦")
    assert (pet.exp, pet.affection, pet.happiness, pet.energy) == (4, 32, 77, 69)

