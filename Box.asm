
// Draw a 32-pixel wide, 20-pixel tall box starting at row 41

(LOOP)
@KBD
D=M
@BLACK
D;JGT

@color
M=0
@DRAW
0;JMP

(BLACK)
@color
M=-1

(DRAW)
@17696
D=A
@addr
M=D
@20
D=A
@rows
M=D

(ROW)
@2
D=A
@cols
M=D

(WORD)
@color
D=M
@addr
A=M
M=D
@addr
M=M+1
@cols
M=M-1
D=M
@WORD
D;JGT

@30
D=A
@addr
M=D+M
@rows
M=M-1
D=M
@ROW
D;JGT
@LOOP
0;JMP
