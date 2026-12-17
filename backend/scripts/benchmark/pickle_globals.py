"""Lists every GLOBAL/STACK_GLOBAL referenced in a pickle without executing it."""
import pickletools, sys
for fn in sys.argv[1:]:
    seen, strs = set(), []
    with open(fn, 'rb') as f:
        for op, arg, pos in pickletools.genops(f):
            if op.name in ('SHORT_BINUNICODE', 'BINUNICODE', 'UNICODE'): strs.append(arg)
            if op.name == 'GLOBAL': seen.add(arg)
            if op.name == 'STACK_GLOBAL': seen.add(' '.join(strs[-2:]))
            if op.name in ('REDUCE','BUILD','INST','OBJ','NEWOBJ'): seen.add('<op '+op.name+'>')
    print(fn, sorted(seen))
