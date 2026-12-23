import sample_reel


def test_timings_run_on_in_order():
    words, caps, timeline, T = sample_reel.timings({'01': 'One small change.', '02': 'It helps a lot, really.'})
    assert [w['text'] for c in caps for w in c['words']] == [w['text'] for w in words]
    assert all(a['e'] <= b['s'] for a, b in zip(words, words[1:]))
    assert timeline[0]['end'] == timeline[1]['start'] and timeline[-1]['end'] == T
    assert all(c['words'][0]['clip'] == c['words'][-1]['clip'] for c in caps)
