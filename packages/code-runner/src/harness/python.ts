/** Python side of the harness, installed once per Pyodide instance. */
export const PY_HARNESS = String.raw`
import sys, json, math, traceback, builtins, io
from typing import *  # LeetCode solutions use List, Optional, ... without importing them
import collections, heapq, bisect, itertools, functools, string, re
from collections import *
from functools import lru_cache, cache, reduce

class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
    def __repr__(self):
        return f"ListNode({self.val})"

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
    def __repr__(self):
        return f"TreeNode({self.val})"

_CM_BASE = {k: v for k, v in globals().items() if not k.startswith("_")}

def _cm_to_list(a, LN):
    d = LN(0); t = d
    for x in a:
        t.next = LN(x); t = t.next
    return d.next

def _cm_to_tree(a, TN):
    if not a or a[0] is None:
        return None
    root = TN(a[0]); q = [root]; i = 1; h = 0
    while h < len(q) and i < len(a):
        n = q[h]; h += 1
        if i < len(a) and a[i] is not None:
            n.left = TN(a[i]); q.append(n.left)
        i += 1
        if i < len(a) and a[i] is not None:
            n.right = TN(a[i]); q.append(n.right)
        i += 1
    return root

def _cm_ser(v, LN, TN):
    if v is None or isinstance(v, (bool, int, str)):
        return v
    if isinstance(v, float):
        return v if math.isfinite(v) else None
    if LN is not None and isinstance(v, LN):
        out = []; g = 0
        while v is not None and g < 100000:
            out.append(v.val); v = v.next; g += 1
        return out
    if TN is not None and isinstance(v, TN):
        res = []; q = [v]; h = 0
        while h < len(q):
            n = q[h]; h += 1
            if n is None:
                res.append(None); continue
            res.append(n.val); q.append(n.left); q.append(n.right)
        while res and res[-1] is None:
            res.pop()
        return res
    if isinstance(v, dict):
        return {str(k): _cm_ser(x, LN, TN) for k, x in v.items()}
    if isinstance(v, (list, tuple, set, frozenset, deque)):
        return [_cm_ser(x, LN, TN) for x in v]
    if hasattr(v, "tolist"):
        return v.tolist()
    return str(v)

def _cm_hint(ann):
    s = ann if isinstance(ann, str) else repr(ann)
    if "ListNode" in s: return "ListNode"
    if "TreeNode" in s: return "TreeNode"
    return None

def _cm_strip_tb(etype, e, tb):
    frames = [f for f in traceback.extract_tb(tb) if f.filename == "solution.py"]
    lines = traceback.format_list(frames) if frames else []
    return ("Traceback (most recent call last):\n" + "".join(lines) if lines else "") + "".join(traceback.format_exception_only(etype, e))

def _cm_run(code, mode, entry, is_method, payload, arg_types, rec_limit):
    out = io.StringIO(); err = io.StringIO()
    old = sys.stdout, sys.stderr, sys.stdin
    sys.stdout, sys.stderr = out, err
    if mode == "stdio":
        sys.stdin = io.StringIO(payload)
    g = dict(_CM_BASE); g["__name__"] = "__main__"; g["__builtins__"] = builtins
    sys.setrecursionlimit(rec_limit)
    result = {"ok": False, "value": "", "error": None, "kind": None}
    try:
        try:
            compiled = compile(code, "solution.py", "exec")
        except SyntaxError as e:
            result["kind"] = "compile_error"; result["error"] = "".join(traceback.format_exception_only(type(e), e))
            return _cm_finish(result, out, err, old, mode)
        exec(compiled, g)
        if mode == "stdio":
            result["ok"] = True
        else:
            LN = g.get("ListNode"); TN = g.get("TreeNode")
            if is_method:
                fn = getattr(g["Solution"](), entry)
            else:
                if entry not in g:
                    raise NameError(f"function '{entry}' was not found in your code")
                fn = g[entry]
            args = json.loads(payload)
            hints = list(arg_types or [])
            if not any(hints):
                try:
                    import inspect
                    params = list(inspect.signature(fn).parameters.values())
                    hints = [_cm_hint(p.annotation) if p.annotation is not inspect.Parameter.empty else None for p in params]
                except (TypeError, ValueError):
                    hints = []
            conv = []
            for i, a in enumerate(args):
                h = hints[i] if i < len(hints) else None
                if h == "ListNode" and LN is not None and isinstance(a, list): a = _cm_to_list(a, LN)
                elif h == "TreeNode" and TN is not None and isinstance(a, list): a = _cm_to_tree(a, TN)
                conv.append(a)
            ret = fn(*conv)
            if ret is None and conv:
                ret = conv[0]
            result["value"] = json.dumps(_cm_ser(ret, LN, TN), separators=(",", ":"))
            result["ok"] = True
    except SystemExit:
        result["ok"] = True
    except KeyboardInterrupt:
        result["kind"] = "time_limit_exceeded"
    except MemoryError:
        result["kind"] = "memory_limit_exceeded"; result["error"] = "MemoryError"
    except RecursionError as e:
        result["kind"] = "runtime_error"; result["error"] = _cm_strip_tb(type(e), e, e.__traceback__)
    except BaseException as e:
        result["kind"] = "runtime_error"; result["error"] = _cm_strip_tb(type(e), e, e.__traceback__)
    return _cm_finish(result, out, err, old, mode)

def _cm_finish(result, out, err, old, mode):
    sys.stdout, sys.stderr, sys.stdin = old
    result["stdout"] = out.getvalue()[:1048576]
    result["stderr"] = err.getvalue()[:1048576]
    if mode == "stdio" and result["ok"]:
        result["value"] = result["stdout"]
    return json.dumps(result)
`;
