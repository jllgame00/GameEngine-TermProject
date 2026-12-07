"""Authored musical compromises offered by the specific visit dialogue."""

A1_SHELF_NOTE = '점주 메모 · 마음을 가라앉힐 판. 익숙한 피아노 합주부터 비교해 보자.'

ALTERNATIVES = {
    ('A', 3, 'RS006'): '혼자 생각할 여백이 먼저인 날. 익숙한 재즈 대신 느린 피아노가 적절한 차선이다.',
    ('B', 3, 'RS006'): '영상 편집에서 쉼의 길이를 정하는 날. 신스 질감 대신 긴 호흡으로 비교할 수 있다.',
    ('C', 2, 'RS001'): '작은 탁자에서 말이 끊기지 않아야 한다. 두 기타 대신 조용한 브러시와 피아노가 차선이다.',
    ('D', 2, 'RS001'): '퇴근 뒤의 조용한 피아노가 중요하다. 긴 현악 대신 느긋한 피아노 합주도 받아들인다.',
    ('H', 1, 'RS004'): '퍼즐을 내려놓고 쉴 날. 피아노와 현 대신 길게 번지는 신스도 괜찮다.',
}


def expected_visit_score(base_score, customer, visit, record_id):
    if base_score == 1 and (customer, visit, record_id) in ALTERNATIVES:
        return 2
    return base_score
