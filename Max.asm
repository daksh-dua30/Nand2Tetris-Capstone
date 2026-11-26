// Stores the larger of RAM[0] and RAM[1] in RAM[2]

@R0
D=M
@R1
D=D-M
@OUTPUT_FIRST
D;JGT

@R1
D=M
@STORE
0;JMP

(OUTPUT_FIRST)
@R0
D=M

(STORE)
@R2
M=D

(END)
@END
0;JMP