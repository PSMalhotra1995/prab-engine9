
def test_imports():
    import prab.engine.generate as gen
    assert hasattr(gen, "initial_phase")
