from compare_run import validate,aligned,prepare,logs,small_log
from matched_run import plan
import pytest

def test_changed_byte():
    params,jobs=plan()
    i,a,k,s=jobs[0]
    with pytest.raises(AssertionError):
        validate(params,[(i,a,k,s+' ')]+jobs[1:],logs(small_log))

def test_changed_token():
    original=[[n] for n in range(704)]
    with pytest.raises(AssertionError):aligned(original,[[10]]+original[1:])

def test_changed_order():
    original=[[n] for n in range(704)]
    with pytest.raises(AssertionError):aligned(original,original[::-1])
    params,jobs=plan()
    with pytest.raises(AssertionError):validate(params,jobs[::-1],logs(small_log))
