"""One strict JSON decoder for direct input and certificate replay."""
import json, math

def decode(stream):
    def unique(pairs):
        obj={}
        for key,value in pairs:
            if key in obj:
                raise ValueError('Duplicate JSON field')
            obj[key]=value
        return obj
    def number(token):
        value=float(token)
        if not math.isfinite(value):
            raise ValueError('Nonfinite number')
        return value
    return json.load(stream,object_pairs_hook=unique,parse_constant=number,parse_float=number)
