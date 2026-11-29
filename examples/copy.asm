; Initialize source array at addresses 100..104
push 100
push 12
store 0
push 100
push 34
store 1
push 100
push 0
store 2
push 100
push 8191
store 3
push 100
push 7
store 4

; Copy source array to addresses 200..204
push 200
push 100
load 0
store 0
push 200
push 100
load 1
store 1
push 200
push 100
load 2
store 2
push 200
push 100
load 3
store 3
push 200
push 100
load 4
store 4
