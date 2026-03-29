#!/usr/bin/env python3
"""Simple debugger with breakpoints, stepping, and variable inspection."""
import sys

class Instruction:
    def __init__(self, op, *args): self.op = op; self.args = args
    def __repr__(self): return f"{self.op} {' '.join(map(str,self.args))}"

class Debugger:
    def __init__(self, code):
        self.code = code; self.ip = 0; self.vars = {}
        self.stack = []; self.breakpoints = set()
        self.history = []; self.running = True
    def set_breakpoint(self, line): self.breakpoints.add(line)
    def remove_breakpoint(self, line): self.breakpoints.discard(line)
    def step(self):
        if self.ip >= len(self.code): self.running = False; return None
        inst = self.code[self.ip]; self.history.append((self.ip, inst))
        op = inst.op
        if op == "PUSH": self.stack.append(inst.args[0])
        elif op == "POP": self.stack.pop()
        elif op == "ADD": b,a = self.stack.pop(),self.stack.pop(); self.stack.append(a+b)
        elif op == "SUB": b,a = self.stack.pop(),self.stack.pop(); self.stack.append(a-b)
        elif op == "MUL": b,a = self.stack.pop(),self.stack.pop(); self.stack.append(a*b)
        elif op == "STORE": self.vars[inst.args[0]] = self.stack.pop()
        elif op == "LOAD": self.stack.append(self.vars.get(inst.args[0], 0))
        elif op == "PRINT": return str(self.stack[-1])
        elif op == "HALT": self.running = False
        self.ip += 1; return None
    def run_until_breakpoint(self):
        outputs = []
        while self.running and self.ip < len(self.code):
            if self.ip in self.breakpoints and self.ip != self.history[-1][0] if self.history else True:
                return outputs, f"Breakpoint at line {self.ip}"
            out = self.step()
            if out: outputs.append(out)
        return outputs, "Program ended"
    def inspect(self):
        return {"ip":self.ip,"stack":self.stack[:],"vars":dict(self.vars),"running":self.running}

def main():
    code = [Instruction("PUSH",10),Instruction("STORE","x"),
            Instruction("PUSH",20),Instruction("STORE","y"),
            Instruction("LOAD","x"),Instruction("LOAD","y"),
            Instruction("ADD"),Instruction("STORE","sum"),
            Instruction("LOAD","sum"),Instruction("PRINT"),Instruction("HALT")]
    dbg = Debugger(code); dbg.set_breakpoint(6)
    print("Step-by-step:")
    for i in range(6):
        dbg.step(); state = dbg.inspect()
        print(f"  [{i}] ip={state['ip']} stack={state['stack']} vars={state['vars']}")
    print(f"  Hit breakpoint at {dbg.ip}")
    out, msg = dbg.run_until_breakpoint()
    print(f"  Continue: {msg}, output: {out}")

if __name__ == "__main__": main()
