// Draws a rectangle on the screen

@SCREEN
D=A
@addr
M=D

@0
D=A
@height
M=D

(LOOP)
@height
D=M
@END
D;JEQ

@addr
A=M
M=-1

@addr
M=M+1

@height
M=M-1

@LOOP
0;JMP

(END)
@END
0;JMP