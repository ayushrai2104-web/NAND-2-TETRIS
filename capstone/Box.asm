// Box.asm - capstone, K = 8
// While any key is pressed, draw a black box; when released, erase it.
// Box: starts at row K = 8, 20 rows tall (rows 8-27),
//      16 * ((8 mod 4) + 1) = 16 pixels wide = 1 word, at the left edge.
// Row r starts at SCREEN + 32*r, so the first word is SCREEN + 256.

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1            // -1 = all 16 pixels on

(DRAW)
    @256            // 32 * 8 (start row)
    D=A
    @SCREEN
    D=D+A
    @addr
    M=D             // addr = SCREEN + 32*8
    @20
    D=A
    @rows
    M=D             // rows = 20

(ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // paint one 16-pixel word
    @32
    D=A
    @addr
    M=D+M           // next row
    @rows
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP
