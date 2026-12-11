from agent.guards import check_message, check_rate_limit


def test_message_checks():
    assert check_message("")[0] is False
    assert check_message("x" * 5000)[0] is False
    assert check_message("Plan a trip")[0] is True


def test_rate_limit_blocks_after_limit():
    for i in range(3):
        assert check_rate_limit("u1", limit=3, window=60, now=100 + i)[0]
    ok, wait = check_rate_limit("u1", limit=3, window=60, now=103)
    assert not ok and wait > 0


def test_rate_limit_window_expires():
    for i in range(3):
        check_rate_limit("u2", limit=3, window=60, now=100 + i)
    assert check_rate_limit("u2", limit=3, window=60, now=200)[0]