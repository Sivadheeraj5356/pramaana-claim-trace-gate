"""Toy proof-carrying arithmetic verifier, not a Lean prover or a Pramaana integration.

Run: python claim_gate.py --self-test
Run: python claim_gate.py evidence.json
Input is JSON: facts maps names to integers; steps contain id, op, args, expected.
Only add/sub/mul, references to prior facts and steps, and exact integer equality.
No eval, model calls, patient data, policy advice, or network access.
"""
import argparse
import json
import sys
import unittest


def verify(doc):
    if not isinstance(doc, dict):
        raise ValueError('document must be an object')
    facts, steps = doc.get('facts'), doc.get('steps')
    if not isinstance(facts, dict) or not isinstance(steps, list):
        raise ValueError('facts object and steps array required')
    known = {}
    for key, value in facts.items():
        if not isinstance(key, str) or not key or type(value) is not int:
            raise ValueError('facts require nonempty names and integers')
        known[key] = value
    trace = []
    ops = {'add': lambda a, b: a+b, 'sub': lambda a, b: a-b,
           'mul': lambda a, b: a*b}
    for step in steps:
        if not isinstance(step, dict):
            raise ValueError('step must be an object')
        sid, op = step.get('id'), step.get('op')
        args, expected = step.get('args'), step.get('expected')
        if not isinstance(sid, str) or not sid or sid in known:
            raise ValueError('duplicate or invalid step id')
        if not isinstance(op, str) or op not in ops:
            raise ValueError('unsupported operation')
        if not isinstance(args, list) or len(args) != 2:
            raise ValueError('exactly two reference names required')
        if any(not isinstance(a, str) or a not in known for a in args):
            raise ValueError('unknown, forward or non-string reference')
        if type(expected) is not int:
            raise ValueError('expected value must be an integer, not bool')
        actual = ops[op](*(known[a] for a in args))
        if actual != expected:
            return {'verified': False, 'failed_step': sid, 'trace': trace,
                    'expected': expected, 'actual': actual}
        known[sid] = actual
        trace.append({'id': sid, 'references': args, 'op': op, 'value': actual})
    if not steps:
        raise ValueError('at least one verified step required')
    return {'verified': True, 'trace': trace}


def example():
    return {'facts': {'unit': 7, 'count': 3, 'discount': 2}, 'steps': [
        {'id': 'gross', 'op': 'mul', 'args': ['unit', 'count'], 'expected': 21},
        {'id': 'net', 'op': 'sub', 'args': ['gross', 'discount'], 'expected': 19}]}


class Tests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(verify(example())['verified'])
    def test_wrong_result(self):
        d=example(); d['steps'][1]['expected']=18
        self.assertEqual(verify(d)['failed_step'], 'net')
    def test_duplicate(self):
        d=example(); d['steps'][0]['id']='unit'
        with self.assertRaises(ValueError): verify(d)
    def test_forward(self):
        d=example(); d['steps'][0]['args']=['net','count']
        with self.assertRaises(ValueError): verify(d)
    def test_bool_fact(self):
        d=example(); d['facts']['unit']=True
        with self.assertRaises(ValueError): verify(d)
    def test_bool_expected(self):
        d=example(); d['steps'][0]['expected']=True
        with self.assertRaises(ValueError): verify(d)
    def test_unknown_operation(self):
        d=example(); d['steps'][0]['op']='exec'
        with self.assertRaises(ValueError): verify(d)
    def test_empty(self):
        with self.assertRaises(ValueError): verify({'facts':{},'steps':[]})
    def test_missing_reference(self):
        d=example(); d['steps'][0]['args']=['missing','count']
        with self.assertRaises(ValueError): verify(d)
    def test_trace(self):
        self.assertEqual(verify(example())['trace'][1]['references'], ['gross','discount'])
    def test_add(self):
        d={'facts':{'a':2,'b':3},'steps':[{'id':'c','op':'add','args':['a','b'],'expected':5}]}
        self.assertEqual(verify(d)['trace'][0]['value'],5)
    def test_no_string_integer(self):
        d=example();d['facts']['unit']='7'
        with self.assertRaises(ValueError): verify(d)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path', nargs='?')
    p.add_argument('--self-test',action='store_true')
    args=p.parse_args()
    if args.self_test:
        unittest.main(argv=[sys.argv[0]])
    elif args.path:
        try:
            with open(args.path, encoding='utf-8') as f: result=verify(json.load(f))
            print(json.dumps(result, indent=2))
            sys.exit(0 if result['verified'] else 1)
        except (ValueError, OSError) as e:
            print(json.dumps({'verified':False,'error':str(e)}));sys.exit(2)
    else:
        print(json.dumps(verify(example()), indent=2))
