import pytest
from fastapi import HTTPException

from daleel import api


def test_limit_blocks_question_11():
    api.question_times.clear()
    for _ in range(10):
        api.check_limit()
    with pytest.raises(HTTPException):
        api.check_limit()