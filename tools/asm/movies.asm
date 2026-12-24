; Subtitles, cards and credits drawn into the decoded picture of a movie, before it goes to the screen (docs/re/engine.md).
; Included by engine.asm. Symbols from engine.py: MOVIES (data of tools/moviedata.py, whose docstring has the layout), MOVIE_COUNT,
; SCRATCH (free memory behind the player's buffers, only during a movie, not zero at the start) and the sizes of its parts.
; The player decodes a frame as 20 strips, 16 px wide and 240 high, 3 bytes a pixel (r, g, b), 48 bytes a row.

DEC         equ 0x8006F5C0      ; the player's state: +C two strip buffers, +14 the one just decoded, +18 two screen
                                ; rectangles, +28 the one in use, +2C rectangle of the strip (x in halfwords: 24 a strip)
MOV_FRAME   equ 0x8006CC6C      ; number of the frame, from 1
MOV_BUFFERS equ 0x8006CC50      ; where the player's buffers lie
MOV_BYTES   equ 0x35A00         ; what they take
ARENA_LEFT  equ 0x80081944      ; bytes left in the transient memory they come from; too few: it starts over at its front
STRIP       equ 48
SUB_ROW     equ 196             ; screen row of the subtitle bitmaps
SUB_ROWS    equ 28              ; two lines of 12, 14 apart, and a row above and below for the outline
BITS        equ 40              ; bytes a row of a bitmap, 1 bit a pixel, halfwords with the left pixel on top
SLOTS       equ 16              ; credit lines drawn ahead; at most 10 are on screen
SLOT_SIZE   equ BITS * 12
TALL        equ 12             ; rows above the middle of the first credit line that its Japanese reaches

PAIRS       equ MOVIES + MOVIE_COUNT * 4
STATE       equ SCRATCH
CARD        equ STATE + STATE_SIZE      ; the unpacked card
; The CPU's own fast memory, 1 KB, which no code of the game uses
FAST        equ 0x1F800000
RED         equ 0                       ; in FAST, a byte a code each: what to add to the picture,
GREEN       equ 0xC0
BLUE        equ 0x180
SHARE       equ 0x240                   ; and what to leave of it before: 0 none, 255 all
UNDO        equ 0x300                   ; in FAST, 4 bytes a colour of the Japanese logo: r, g, b to take away
LEAST       equ 0x300                   ; the same place for a card of letters: darkest a level can have been under the white
SPARE       equ 12                      ; levels the movie's compression may be off (movtext.py)
EDGE_BITS   equ SCRATCH + SCRATCH_SIZE - BITS * SUB_ROWS
INK_BITS    equ EDGE_BITS - BITS * SUB_ROWS
SLOT_BITS   equ INK_BITS - SLOT_SIZE * SLOTS

S_TAGS      equ 0x00            ; the credit line in each slot, -1 none
S_SUB       equ 0x40            ; the text in INK_BITS, -1 none
S_SUB_ON    equ 0x44
S_CARD      equ 0x48            ; the card that is or comes next, 0 = none
S_STAGE     equ 0x4C            ; what is done of it: 1 unpacked, 2 and 3 its dark edge
S_CARD_ON   equ 0x50
S_ENGLISH   equ 0x54            ; its strength in this frame, 0-256
S_UNDO      equ 0x58            ; 0 = the Japanese is filled, else 0x8000 / (256 - its strength)
S_TABLE     equ 0x5C            ; the strength TABLE is for, -1 none
S_CORNER    equ 0x60            ; r, g, b of the frame's top left corner
S_CREDITS   equ 0x64            ; the credits' record, 0 = not in this frame
S_SCROLL    equ 0x68
S_FIRST     equ 0x6C            ; lines on screen: first, one after the last
S_LAST      equ 0x70
S_CLEAR     equ 0x74            ; first row that is made black
S_COLOURS   equ 0x78            ; 8 colours, faded
S_LETTERS   equ 0x98            ; the card's letters, a byte a pixel
S_END       equ 0x9C

C_ENGLISH   equ 0               ; head of a card (tools/moviedata.py)
C_UNDO      equ 2
C_FILL      equ 4
C_UNDOING   equ 6
C_LOGO      equ 8
C_CODES     equ 10
C_COLOURS   equ 14
C_FLAT      equ 18
C_LETTERS   equ 20
C_X         equ 22
C_Y         equ 24
C_COLUMNS   equ 26
C_ROWS      equ 28
C_INK       equ 30
C_LEVELS    equ 34

.if S_END > STATE_SIZE || INK_BITS != SCRATCH + SCRATCH_SIZE - BITS_SIZE || SLOT_SIZE * SLOTS != SLOTS_SIZE
    .error "the parts of the scratch memory differ from tools/moviedata.py"
.endif

movie_now:                      ; the running movie's record, 0 = none or nothing to draw
    .word 0

; ---- instead of the player's sprintf(name, format, number of the movie)
movie_begin:
    sltiu v0, a2, MOVIE_COUNT
    beqz  v0, @@set
    li    v1, 0
    sll   v0, a2, 2
    lui   v1, hi(MOVIES)
    addu  v1, v1, v0
    lw    v1, lo(MOVIES)(v1)
@@set:
    lui   v0, hi(movie_now)
    bnez  v1, @@go
    sw    v1, lo(movie_now)(v0)
    j     sprintf
    nop
@@go:
    lui   v0, hi(ARENA_LEFT)    ; the player's buffers to the front, so that SCRATCH is behind them
    sw    zero, lo(ARENA_LEFT)(v0)
    addiu sp, sp, -0x28
    sw    ra, 0x24(sp)
    sw    a0, 0x20(sp)
    sw    a1, 0x1C(sp)
    sw    a2, 0x18(sp)
    sw    s1, 0x14(sp)
    lui   s1, hi(STATE)
    addiu s1, s1, lo(STATE)
    li    t0, -1
    li    t1, SLOTS
    move  t2, s1
@@tag:
    sw    t0, S_TAGS(t2)
    addiu t1, t1, -1
    bnez  t1, @@tag
    addiu t2, t2, 4
    sw    t0, S_SUB(s1)
    sw    t0, S_TABLE(s1)
    sw    zero, S_SUB_ON(s1)
    sw    zero, S_STAGE(s1)
    sw    zero, S_CARD_ON(s1)
    sw    zero, S_CREDITS(s1)
    lw    v0, 4(v1)
    nop
    beqz  v0, @@none
    sw    v0, S_CARD(s1)
@@prepare:                      ; the first card may stand in the first frame
    jal   card_step
    nop
    lw    v0, S_STAGE(s1)
    nop
    slti  v0, v0, 3
    bnez  v0, @@prepare
    nop
@@none:
    lw    ra, 0x24(sp)
    lw    a0, 0x20(sp)
    lw    a1, 0x1C(sp)
    lw    a2, 0x18(sp)
    lw    s1, 0x14(sp)
    j     sprintf
    addiu sp, sp, 0x28

; ---- instead of the call after the movie
movie_end:
    lui   v0, hi(movie_now)
    j     movie_after
    sw    zero, lo(movie_now)(v0)

; ---- instead of DecDCTin(a0, a1), as a frame's decoding starts: finds what this frame shows and draws its bitmaps
movie_frame:
    lui   v0, hi(movie_now)
    lw    v0, lo(movie_now)(v0)
    lui   v1, hi(MOV_BUFFERS)
    beqz  v0, @@plain
    nop
    lw    v1, lo(MOV_BUFFERS)(v1)
    lui   t0, hi(SCRATCH - MOV_BYTES)
    addiu t0, t0, lo(SCRATCH - MOV_BYTES)
    beq   v1, t0, @@go
    lui   v1, hi(movie_now)
    sw    zero, lo(movie_now)(v1) ; not where they should be: leave the movie alone
@@plain:
    j     dec_dct_in
    nop
@@go:
    addiu sp, sp, -0x38
    sw    ra, 0x34(sp)
    sw    a0, 0x30(sp)
    sw    a1, 0x2C(sp)
    sw    s0, 0x10(sp)
    sw    s1, 0x14(sp)
    sw    s2, 0x18(sp)
    sw    s3, 0x1C(sp)
    sw    s4, 0x20(sp)
    sw    s5, 0x24(sp)
    sw    s6, 0x28(sp)
    move  s0, v0                ; s0 = movie
    lui   s1, hi(STATE)
    addiu s1, s1, lo(STATE)     ; s1 = state
    lui   s2, hi(MOV_FRAME)
    lw    s2, lo(MOV_FRAME)(s2)
    sw    zero, S_SUB_ON(s1)
    addiu s2, s2, -1            ; s2 = frame, from 0 as in the tables

    lw    t0, 0(s0)             ; subtitles, in order
    nop
    beqz  t0, @@cards
    nop
@@sub:
    lh    v0, 0(t0)
    lh    v1, 2(t0)
    slt   v0, s2, v0
    bnez  v0, @@cards
    slt   v1, v1, s2
    bnez  v1, @@sub
    addiu t0, t0, 8
    lw    s3, -4(t0)
    li    v0, 1
    lw    v1, S_SUB(s1)
    sw    v0, S_SUB_ON(s1)
    beq   v1, s3, @@cards
    lui   a0, hi(INK_BITS)
    sw    s3, S_SUB(s1)
    addiu a0, a0, lo(INK_BITS)
    jal   clear                 ; both bitmaps
    li    a1, BITS * SUB_ROWS * 2 / 16
    lui   a0, hi(INK_BITS)
    addiu a0, a0, lo(INK_BITS)
    move  a1, s3
    jal   render
    li    a2, 1
    jal   outline
    nop

@@cards:
    lw    s3, S_CARD(s1)
    sw    zero, S_CARD_ON(s1)
    beqz  s3, @@credits
    nop
    lh    v0, 2(s3)
    li    t0, -1
    slt   v0, v0, s2
    beqz  v0, @@this_card
    nop
    addiu s3, s3, 8             ; over: on to the next one
    lw    v0, 4(s3)
    sw    zero, S_STAGE(s1)
    beqz  v0, @@last_card
    sw    t0, S_TABLE(s1)
    b     @@this_card
    sw    s3, S_CARD(s1)
@@last_card:
    b     @@credits
    sw    zero, S_CARD(s1)
@@this_card:
    lw    v0, S_STAGE(s1)
    nop
    slti  v0, v0, 3
    beqz  v0, @@ready
    nop
    jal   card_step
    nop
    b     @@credits
    nop
@@ready:
    lh    v0, 0(s3)
    lui   s4, hi(CARD)
    subu  t0, s2, v0            ; frames since its first
    bltz  t0, @@credits
    addiu s4, s4, lo(CARD)      ; s4 = card
    li    v0, 1
    sw    v0, S_CARD_ON(s1)
    lhu   v0, C_ENGLISH(s4)
    lhu   v1, C_UNDO(s4)
    addu  v0, v0, s4
    addu  v0, v0, t0
    lbu   a1, 0(v0)
    sw    zero, S_UNDO(s1)
    srl   v0, a1, 7
    addu  a1, a1, v0            ; 0 to 256
    beqz  v1, @@strengths
    sw    a1, S_ENGLISH(s1)
    addu  v1, v1, s4
    addu  v1, v1, t0
    lbu   a0, 0(v1)
    nop
    beqz  a0, @@strengths
    nop
    jal   undo_table
    nop
    lw    a1, S_ENGLISH(s1)
@@strengths:
    lw    v0, S_TABLE(s1)
    nop
    beq   v0, a1, @@credits
    nop
    jal   card_table
    sw    a1, S_TABLE(s1)

@@credits:
    lw    s3, 8(s0)
    sw    zero, S_CREDITS(s1)
    beqz  s3, @@done
    nop
    lw    t0, 8(s3)
    lh    v1, 4(s3)
    lh    v0, 0(t0)             ; the first point is the first frame
    slt   v1, s2, v1
    beqz  v1, @@done
    slt   v0, s2, v0
    bnez  v0, @@done
    nop
    sw    s3, S_CREDITS(s1)
@@point:
    lh    v0, 8(t0)
    nop
    slt   v0, s2, v0
    beqz  v0, @@point
    addiu t0, t0, 8
    lh    v0, -8(t0)
    lhu   v1, -4(t0)            ; rows a frame, 8.8
    subu  v0, s2, v0
    mult  v0, v1
    lh    s5, -6(t0)
    lhu   t2, -2(t0)            ; strength, 0 to 256
    mflo  v0
    srl   v0, v0, 8
    addu  s5, s5, v0            ; s5 = row of the strip at the top of the screen: negative at first
    sw    s5, S_SCROLL(s1)
    lw    t0, 0x0C(s3)          ; the colours
    li    t1, 32
    addiu t3, s1, S_COLOURS
@@colour:
    lbu   v0, 0(t0)
    addiu t0, t0, 1
    mult  v0, t2
    addiu t1, t1, -1
    addiu t3, t3, 1
    mflo  v0
    srl   v0, v0, 8
    bnez  t1, @@colour
    sb    v0, -1(t3)
    lw    s3, 0(s3)             ; s3 = line, s4 = its number. The last one is far below everything
    li    s4, 0
    lh    v0, 0(s3)             ; the picture before fades out while the first line rises over it: it is gone at row 0
    nop
    subu  v0, v0, s5
    bltz  s5, @@under
    addiu v0, v0, -TALL
    li    v0, 0
@@under:
    slti  v1, v0, 240
    bnez  v1, @@above
    sw    v0, S_CLEAR(s1)
    li    v0, 239
    sw    v0, S_CLEAR(s1)
@@above:
    lh    v0, 0(s3)
    addiu s3, s3, 8
    addiu v0, v0, 6
    slt   v0, s5, v0
    beqz  v0, @@above
    addiu s4, s4, 1
    addiu s3, s3, -8
    addiu s4, s4, -1
    sw    s4, S_FIRST(s1)
@@line:
    lh    v0, 0(s3)
    addiu v1, s5, 240 + 6
    slt   v0, v0, v1
    beqz  v0, @@lines_done
    andi  v0, s4, SLOTS - 1
    sll   v1, v0, 2
    addu  v1, v1, s1
    lw    t0, S_TAGS(v1)
    sll   s6, v0, 9             ; slot * 480
    beq   t0, s4, @@next_line
    sll   v0, v0, 5
    subu  s6, s6, v0
    sw    s4, S_TAGS(v1)
    lui   v0, hi(SLOT_BITS)
    addiu v0, v0, lo(SLOT_BITS)
    addu  s6, s6, v0
    move  a0, s6
    jal   clear
    li    a1, SLOT_SIZE / 16
    lw    a1, 4(s3)
    move  a0, s6
    jal   render
    li    a2, 0
@@next_line:
    addiu s3, s3, 8
    b     @@line
    addiu s4, s4, 1
@@lines_done:
    sw    s4, S_LAST(s1)

@@done:
    lw    ra, 0x34(sp)
    lw    a0, 0x30(sp)
    lw    a1, 0x2C(sp)
    lw    s0, 0x10(sp)
    lw    s1, 0x14(sp)
    lw    s2, 0x18(sp)
    lw    s3, 0x1C(sp)
    lw    s4, 0x20(sp)
    lw    s5, 0x24(sp)
    lw    s6, 0x28(sp)
    j     dec_dct_in
    addiu sp, sp, 0x38

; ---- clear(a0 = address, a1 = number of 16-byte blocks)
clear:
    addiu a1, a1, -1
    sw    zero, 0(a0)
    sw    zero, 4(a0)
    sw    zero, 8(a0)
    sw    zero, 12(a0)
    bnez  a1, clear
    addiu a0, a0, 16
    jr    ra
    nop

; ---- card_step(): s1 = state. Prepares S_CARD, a third of the work a call
card_step:
    lw    v0, S_STAGE(s1)
    lui   t9, hi(CARD)
    addiu t9, t9, lo(CARD)      ; t9 = card
    addiu v1, v0, 1
    beqz  v0, card_unpack
    sw    v1, S_STAGE(s1)
    lhu   t0, C_COLUMNS(t9)
    lhu   a3, C_ROWS(t9)        ; a3 = bytes a column
    lw    a0, S_LETTERS(s1)
    mult  t0, a3
    addiu v0, v0, -1
    mflo  a1                    ; a1 = pixels
    bnez  v0, @@across
    addu  a2, a0, a3
    ; up and down: the high half becomes the highest level of the pixel and those above and below. The border is empty,
    ; so nothing comes over from the next column
    li    t0, 0                 ; t0 = level above, t1 = its own
    lbu   t1, 0(a2)
    nop
@@down:
    lbu   t2, 1(a2)             ; t2 = level below
    addiu a1, a1, -1
    slt   v0, t0, t2
    beqz  v0, @@down_1
    move  t3, t0
    move  t3, t2
@@down_1:
    slt   v0, t3, t1
    beqz  v0, @@down_2
    move  t0, t1
    move  t3, t1
@@down_2:
    sll   t3, t3, 4
    or    t3, t3, t1
    sb    t3, 0(a2)
    move  t1, t2
    bnez  a1, @@down
    addiu a2, a2, 1
    jr    ra
    nop
    ; left and right: the same with the high halves. The result goes a column further left, where nothing is needed any more
@@across:
    addu  a3, a2, a3
@@right:
    lbu   t0, 0(a0)             ; a0, a2, a3 = left, own, right
    lbu   t1, 0(a2)
    lbu   t2, 0(a3)
    addiu a1, a1, -1
    andi  t3, t1, 15
    srl   t0, t0, 4
    srl   t1, t1, 4
    srl   t2, t2, 4
    slt   v0, t0, t1
    beqz  v0, @@right_1
    addiu a2, a2, 1
    move  t0, t1
@@right_1:
    slt   v0, t0, t2
    beqz  v0, @@right_2
    addiu a3, a3, 1
    move  t0, t2
@@right_2:
    sll   t0, t0, 4
    or    t0, t0, t3
    sb    t0, 0(a0)
    bnez  a1, @@right
    addiu a0, a0, 1
    jr    ra
    nop

card_unpack:                    ; t9 = card
    lw    v0, S_CARD(s1)
    move  a1, t9                ; a1 = to
    lw    a0, 4(v0)             ; a0 = from
    nop
    lhu   a2, 0(a0)
    addiu a0, a0, 2
    addu  a2, a2, a1            ; a2 = end
@@group:
    lbu   t0, 0(a0)
    addiu a0, a0, 1
    li    t1, 8
@@item:
    beq   a1, a2, @@unpacked
    andi  t2, t0, 1
    beqz  t2, @@repeat
    srl   t0, t0, 1
    lbu   v0, 0(a0)
    addiu a0, a0, 1
    sb    v0, 0(a1)
    b     @@next
    addiu a1, a1, 1
@@repeat:
    lbu   v0, 0(a0)
    lbu   v1, 1(a0)
    addiu a0, a0, 2
    sll   v1, v1, 8
    or    v0, v0, v1
    andi  t3, v0, 31
    addiu t3, t3, 3
    srl   v0, v0, 5
    subu  v0, a1, v0
@@copy:
    lbu   v1, -1(v0)
    addiu v0, v0, 1
    addiu t3, t3, -1
    sb    v1, 0(a1)
    bnez  t3, @@copy
    addiu a1, a1, 1
@@next:
    addiu t1, t1, -1
    bnez  t1, @@item
    nop
    b     @@group
    nop
@@unpacked:
    lhu   a0, C_LETTERS(t9)
    li    v0, 3
    bnez  a0, @@letters
    addu  a0, a0, t9            ; a0 = levels, 4 bits each
    jr    ra                    ; the logo needs nothing else
    sw    v0, S_STAGE(s1)
@@letters:                      ; a byte each, between two empty columns
    addiu a1, a1, 3
    srl   a1, a1, 2
    sll   a1, a1, 2
    sw    a1, S_LETTERS(s1)
    lhu   t0, C_COLUMNS(t9)
    lhu   a3, C_ROWS(t9)
    nop
    mult  t0, a3
    move  t1, a3
@@before:
    sb    zero, 0(a1)
    addiu t1, t1, -1
    bnez  t1, @@before
    addiu a1, a1, 1
    mflo  t0
    addu  t0, t0, a1            ; t0 = end
@@two:
    lbu   v0, 0(a0)
    addiu a0, a0, 1
    andi  v1, v0, 15
    sb    v1, 0(a1)
    srl   v0, v0, 4
    sb    v0, 1(a1)
    addiu a1, a1, 2
    sltu  v0, a1, t0
    bnez  v0, @@two
    nop
@@after:
    sb    zero, 0(t0)
    addiu a3, a3, -1
    bnez  a3, @@after
    addiu t0, t0, 1
    jr    ra
    nop

; ---- undo_table(a0 = strength of the Japanese logo, 0-255, below half; s1 = state, s4 = card): what to take away.
; picture = (shown - k * logo) / (1 - k)
undo_table:
    srl   v0, a0, 7
    addu  a0, a0, v0            ; 0 to 256
    li    v0, 256
    subu  v0, v0, a0
    li    v1, 0x8000
    div   v1, v0
    lhu   t0, C_COLOURS(s4)
    lhu   t1, C_COLOURS + 2(s4)
    addu  t0, t0, s4
    sll   t1, t1, 2             ; t1 = bytes
    li    t2, FAST + UNDO
    mflo  t3                    ; 1 / (1 - k), 7 bits after the point
    sw    t3, S_UNDO(s1)
    nop
    mult  t3, a0
    nop
    nop
    mflo  t3                    ; k / (1 - k), 15 bits
@@byte:
    lbu   v0, 0(t0)
    addiu t0, t0, 1
    mult  v0, t3
    addiu t1, t1, -1
    addiu t2, t2, 1
    mflo  v0
    addiu v0, v0, 0x4000
    srl   v0, v0, 15
    bnez  t1, @@byte
    sb    v0, -1(t2)
    jr    ra
    nop

; ---- card_table(a1 = strength 0-256; s4 = card): RED, GREEN, BLUE, SHARE by code. Shown = picture * share + colours
card_table:
    move  t8, ra
    li    t9, FAST
    lhu   v0, C_LETTERS(s4)
    addiu a2, s4, C_LEVELS      ; a2 = strength of the edge by level: the high half of a code
    beqz  v0, @@logo
    addiu a3, s4, C_LEVELS + 16 ; a3 = of the letters: the low half
    lbu   t2, C_INK(s4)
    lbu   t3, C_INK + 1(s4)
    lbu   t4, C_INK + 2(s4)
@@edge:
    lbu   t0, 0(a2)
    addiu a2, a2, 1
    srl   v0, t0, 7
    addu  t0, t0, v0
    mult  t0, a1
    addiu a0, s4, C_LEVELS + 16
    mflo  t0
    srl   t0, t0, 8
@@ink:
    lbu   t1, 0(a0)
    addiu a0, a0, 1
    srl   v0, t1, 7
    addu  t1, t1, v0
    mult  t1, a1
    nop
    nop
    mflo  t1
    jal   card_code
    srl   t1, t1, 8
    addiu v0, a3, 16
    bne   a0, v0, @@ink
    nop
    addiu v0, a3, -4            ; 12 levels of the 16: the columns in FAST end there
    bne   a2, v0, @@edge
    nop
    ; LEAST: (level - 255 * k) / (1 - k) - SPARE, not under 0
    li    t0, 256
    subu  t0, t0, a1            ; t0 = 1 - k, 8 bits after the point; 0 at full strength: everything is possible
    beqz  t0, @@divided
    li    t1, 0
    lui   v0, 1
    div   v0, t0
    nop
    mflo  t1                    ; t1 = 1 / (1 - k), 8 bits after the point
@@divided:
    sll   v0, a1, 8
    subu  t2, a1, v0            ; t2 = 256 * level - 255 * strength, from level 0
    li    t3, FAST + LEAST
    addiu t4, t3, 256
@@level:
    blez  t2, @@store
    li    v0, 0
    multu t2, t1
    nop
    mflo  v0
    srl   v0, v0, 16
    addiu v0, v0, -SPARE
    bgez  v0, @@store
    nop
    li    v0, 0
@@store:
    sb    v0, 0(t3)
    addiu t3, t3, 1
    bne   t3, t4, @@level
    addiu t2, t2, 256
    jr    t8
    nop
@@logo:
    lhu   a0, C_CODES(s4)
    lhu   a2, C_CODES + 2(s4)
    addu  a0, a0, s4
@@code:
    lbu   t1, 0(a0)
    lbu   t2, 1(a0)
    srl   v0, t1, 7
    addu  t1, t1, v0
    mult  t1, a1
    lbu   t3, 2(a0)
    lbu   t4, 3(a0)
    li    t0, 0
    mflo  t1
    addiu a0, a0, 4
    addiu a2, a2, -1
    jal   card_code
    srl   t1, t1, 8
    bnez  a2, @@code
    nop
    jr    t8
    nop

; card_code(t0 = strength of the dark edge, 0-256, t1 = of the ink over it; t2, t3, t4 = r, g, b of the ink): the next of TABLE
card_code:
    li    v0, 256
    subu  t5, v0, t1            ; left of what is below the ink
    mult  t0, t5
    nop
    nop
    mflo  t6
    srl   t6, t6, 8             ; t6 = share of the edge: (16, 16, 40)
    subu  t5, t5, t6            ; t5 = share of the picture
    mult  t2, t1
    srl   v0, t5, 8
    subu  t5, t5, v0            ; 256 is 255
    sb    t5, SHARE(t9)
    sll   t7, t6, 4
    addiu t7, t7, 128
    mflo  v0
    addu  v0, v0, t7
    srl   v0, v0, 8
    mult  t3, t1
    sb    v0, RED(t9)
    addiu t9, t9, 1
    sll   v1, t6, 5
    mflo  v0
    addu  v0, v0, t7
    srl   v0, v0, 8
    mult  t4, t1
    sb    v0, GREEN - 1(t9)
    sll   t7, t6, 3
    addu  v1, v1, t7
    addiu v1, v1, 128
    mflo  v0
    addu  v0, v0, v1
    srl   v0, v0, 8
    jr    ra
    sb    v0, BLUE - 1(t9)

; ---- render(a0 = bitmap, a1 = text, a2 = 1 bold, 0 not): proportional letters. In the text, 1 y x moves the pen, and
; 80 to FF stand for two bytes each (the table after the movies'), which may be such pairs again
render:
    move  t8, a0                ; t8 = row of the bitmap, t9 = x
    li    t9, 0
    move  a3, sp                ; what is still to come of the pairs waits on the stack
@@next:
    beq   sp, a3, @@read
    nop
    lw    v0, 0(sp)
    b     @@have
    addiu sp, sp, 4
@@read:
    lbu   v0, 0(a1)
    addiu a1, a1, 1
@@have:
    beqz  v0, @@end
    slti  v1, v0, 0x80
    bnez  v1, @@letter
    li    v1, 1
    sll   v0, v0, 1
    lui   v1, hi(PAIRS - 0x100)
    addu  v1, v1, v0
    addiu v1, v1, lo(PAIRS - 0x100)
    lbu   t0, 1(v1)
    lbu   v0, 0(v1)
    addiu sp, sp, -4
    b     @@have
    sw    t0, 0(sp)
@@letter:
    beq   v0, v1, @@move
    addiu v0, v0, -0x20
    sll   t0, v0, 4             ; * 26 (record size)
    sll   t1, v0, 3
    addu  t0, t0, t1
    sll   t1, v0, 1
    addu  t0, t0, t1
    lui   t1, hi(FONT)
    addiu t1, t1, lo(FONT)
    addu  t0, t0, t1            ; t0 = glyph
    lbu   t1, 0(t0)             ; t1 = advance
    srl   t2, t9, 4
    sll   t2, t2, 1
    addu  t2, t2, t8            ; t2 = halfword
    andi  t3, t9, 15
    li    t4, 16
    subu  t4, t4, t3
    li    t5, 12
@@row:
    lhu   t6, 2(t0)
    lhu   t7, 0(t2)
    srlv  v0, t6, a2            ; bold: each pixel once more on its right
    or    t6, t6, v0
    srlv  v0, t6, t3
    or    v0, v0, t7
    sh    v0, 0(t2)
    lhu   t7, 2(t2)
    sllv  v0, t6, t4
    or    v0, v0, t7
    sh    v0, 2(t2)
    addiu t0, t0, 2
    addiu t5, t5, -1
    bnez  t5, @@row
    addiu t2, t2, BITS
    addu  t9, t9, a2
    b     @@next
    addu  t9, t9, t1
@@move:
    lbu   v0, 0(a1)
    lbu   t9, 1(a1)
    addiu a1, a1, 2
    sll   t8, v0, 5
    sll   v0, v0, 3
    addu  t8, t8, v0
    b     @@next
    addu  t8, t8, a0
@@end:
    jr    ra
    nop

; ---- outline(): EDGE_BITS = INK_BITS grown by a pixel on all sides (its first and last row are empty)
outline:
    lui   t0, hi(INK_BITS + BITS)
    addiu t0, t0, lo(INK_BITS + BITS)
    lui   t1, hi(EDGE_BITS)
    addiu t1, t1, lo(EDGE_BITS)
    li    t2, BITS * (SUB_ROWS - 2) / 2
@@word:
    lhu   v0, 0(t0)
    lhu   t3, -2(t0)
    lhu   t4, 2(t0)
    sll   v1, v0, 1
    or    v1, v1, v0
    srl   v0, v0, 1
    or    v1, v1, v0
    sll   t3, t3, 15
    or    v1, v1, t3
    srl   t4, t4, 15
    or    v1, v1, t4
    lhu   t3, 0(t1)
    lhu   t4, BITS(t1)
    or    t3, t3, v1
    sh    t3, 0(t1)
    or    t4, t4, v1
    sh    t4, BITS(t1)
    lhu   t3, BITS * 2(t1)
    addiu t2, t2, -1
    or    t3, t3, v1
    sh    t3, BITS * 2(t1)
    addiu t0, t0, 2
    bnez  t2, @@word
    addiu t1, t1, 2
    jr    ra
    nop

; ---- a strip has been decoded; the player is about to have the next one decoded and to send this one to the screen
movie_strip:
    lui   v0, hi(movie_now)
    lw    v0, lo(movie_now)(v0)
    lui   a2, hi(DEC)
    beqz  v0, @@out
    addiu a2, a2, lo(DEC)
    addiu sp, sp, -0x38
    sw    ra, 0x34(sp)
    sw    s0, 0x10(sp)
    sw    s1, 0x14(sp)
    sw    s2, 0x18(sp)
    sw    s3, 0x1C(sp)
    sw    s4, 0x20(sp)
    sw    s5, 0x24(sp)
    sw    s6, 0x28(sp)
    sw    s7, 0x2C(sp)
    lw    v0, 0x28(a2)
    lh    v1, 0x2C(a2)
    sll   v0, v0, 3
    addu  v0, v0, a2
    lh    v0, 0x18(v0)
    li    t0, 0xAAB
    subu  v0, v1, v0
    mult  v0, t0
    lw    v1, 0x14(a2)
    lui   s2, hi(STATE)
    addiu s2, s2, lo(STATE)     ; s2 = state
    mflo  s0
    srl   s0, s0, 16            ; s0 = strip, 0 to 19 (/ 24)
    sll   v1, v1, 2
    addu  v1, v1, a2
    lw    s1, 0x0C(v1)          ; s1 = pixels
    lw    v0, S_CARD_ON(s2)
    nop
    beqz  v0, @@card_done
    nop
    jal   draw_card
    nop
@@card_done:
    lw    v0, S_CREDITS(s2)
    nop
    beqz  v0, @@credits_done
    nop
    jal   draw_credits
    nop
@@credits_done:
    lw    v0, S_SUB_ON(s2)
    nop
    beqz  v0, @@sub_done
    sll   s3, s0, 1
    lui   a0, hi(EDGE_BITS)
    addiu a0, a0, lo(EDGE_BITS)
    addu  a0, a0, s3
    addiu a1, s1, SUB_ROW * STRIP
    li    a2, SUB_ROWS
    jal   draw_bits
    li    a3, 0
    lui   a0, hi(INK_BITS)
    addiu a0, a0, lo(INK_BITS)
    addu  a0, a0, s3
    addiu a1, s1, SUB_ROW * STRIP
    li    a2, SUB_ROWS
    lui   a3, 0xF0
    jal   draw_bits
    ori   a3, a3, 0xF0F0
@@sub_done:
    lw    ra, 0x34(sp)
    lw    s0, 0x10(sp)
    lw    s1, 0x14(sp)
    lw    s2, 0x18(sp)
    lw    s3, 0x1C(sp)
    lw    s4, 0x20(sp)
    lw    s5, 0x24(sp)
    lw    s6, 0x28(sp)
    lw    s7, 0x2C(sp)
    addiu sp, sp, 0x38
    lui   a2, hi(DEC)
    addiu a2, a2, lo(DEC)
@@out:
    j     strip_back
    lwl   v0, 0x2F(a2)          ; the second replaced instruction

; ---- draw_bits(a0 = bitmap, a1 = pixels, a2 = rows, a3 = colour 0xBBGGRR): the set pixels of 16 columns
draw_bits:
    srl   t0, a3, 8
    srl   t1, a3, 16
@@row:
    lhu   v0, 0(a0)
    addiu a0, a0, BITS
    beqz  v0, @@skip
    move  v1, a1
    sll   v0, v0, 16
@@pixel:
    bgez  v0, @@clear
    sll   v0, v0, 1
    sb    a3, 0(v1)
    sb    t0, 1(v1)
    sb    t1, 2(v1)
@@clear:
    bnez  v0, @@pixel
    addiu v1, v1, 3
@@skip:
    addiu a2, a2, -1
    bnez  a2, @@row
    addiu a1, a1, STRIP
    jr    ra
    nop

; ---- draw_credits(): s0 = strip, s1 = pixels, s2 = state
draw_credits:
    addiu sp, sp, -0x20
    sw    ra, 0x1C(sp)
    lw    v0, S_CLEAR(s2)
    li    a1, 240
    subu  a1, a1, v0
    sll   v1, a1, 1
    addu  a1, a1, v1            ; three blocks a row
    sll   a0, v0, 5
    sll   v0, v0, 4
    addu  a0, a0, v0
    jal   clear
    addu  a0, a0, s1
    lw    s3, S_FIRST(s2)       ; s3 = number of the line, s4 = the line
    lw    s4, S_CREDITS(s2)
    sll   v0, s3, 3
    lw    s4, 0(s4)
    nop
    addu  s4, s4, v0
@@line:
    lw    v0, S_LAST(s2)
    lh    v1, 0(s4)
    beq   v0, s3, @@end
    lw    t0, S_SCROLL(s2)
    andi  a0, s3, SLOTS - 1
    subu  v1, v1, t0
    addiu v1, v1, -6            ; v1 = screen row
    sll   t0, a0, 9
    sll   a0, a0, 5
    subu  a0, t0, a0
    sll   t0, s0, 1
    addu  a0, a0, t0
    lui   t0, hi(SLOT_BITS)
    addiu t0, t0, lo(SLOT_BITS)
    addu  a0, a0, t0            ; a0 = the strip's part of the slot
    li    a2, 12
    bgez  v1, @@bottom
    addiu t1, v1, 12 - 240
    addu  a2, a2, v1            ; over the edge at the top
    sll   t2, v1, 5
    subu  a0, a0, t2
    sll   t2, v1, 3
    subu  a0, a0, t2
    li    v1, 0
@@bottom:
    blez  t1, @@inside
    slti  t0, s0, 10
    subu  a2, a2, t1
@@inside:
    blez  a2, @@next
    move  v0, s4
    bnez  t0, @@left            ; the right half has its own colour: name beside role
    nop
    addiu v0, v0, 1
@@left:
    lbu   v0, 2(v0)
    sll   t1, v1, 5
    sll   v0, v0, 2
    addu  v0, v0, s2
    lw    a3, S_COLOURS(v0)
    sll   v1, v1, 4
    addu  a1, s1, t1
    jal   draw_bits
    addu  a1, a1, v1
@@next:
    addiu s3, s3, 1
    b     @@line
    addiu s4, s4, 8
@@end:
    lw    ra, 0x1C(sp)
    addiu sp, sp, 0x20
    jr    ra
    nop

; ---- draw_card(): s0 = strip, s1 = pixels, s2 = state
draw_card:
    addiu sp, sp, -0x20
    sw    ra, 0x1C(sp)
    lui   s3, hi(CARD)
    addiu s3, s3, lo(CARD)      ; s3 = card
    bnez  s0, @@japanese
    lhu   v0, C_FLAT(s3)
    move  a0, s1                ; the first strip has the corner: the mean of 4 x 4 pixels
    beqz  v0, @@japanese
    addiu t0, s2, S_CORNER
    li    t1, 3
@@channel:
    li    t2, 4
    li    t3, 0
    move  a1, a0
@@corner_row:
    lbu   v0, 0(a1)
    lbu   v1, 3(a1)
    addu  t3, t3, v0
    lbu   v0, 6(a1)
    addu  t3, t3, v1
    lbu   v1, 9(a1)
    addu  t3, t3, v0
    addu  t3, t3, v1
    addiu t2, t2, -1
    bnez  t2, @@corner_row
    addiu a1, a1, STRIP
    srl   t3, t3, 4
    sb    t3, 0(t0)
    addiu t0, t0, 1
    addiu t1, t1, -1
    bnez  t1, @@channel
    addiu a0, a0, 1
@@japanese:
    lw    v0, S_UNDO(s2)
    lhu   a0, C_FILL(s3)
    beqz  v0, @@fill
    lui   a1, hi(fill_span)
    lhu   a0, C_UNDOING(s3)
    lui   a1, hi(undo_span)
    b     @@take_away
    addiu a1, a1, lo(undo_span)
@@fill:
    addiu a1, a1, lo(fill_span)
@@take_away:
    jal   draw_layer
    nop
    lw    v0, S_ENGLISH(s2)
    lhu   a0, C_LOGO(s3)
    beqz  v0, @@end
    lui   a1, hi(mix_span)
    beqz  a0, @@letters
    nop
    jal   draw_layer
    addiu a1, a1, lo(mix_span)
    b     @@end
    nop
@@letters:
    lhu   s5, C_X(s3)
    lhu   s6, C_COLUMNS(s3)
    sll   v0, s0, 4
    subu  s5, v0, s5            ; s5 = column of the letters
    lhu   v0, C_Y(s3)
    lhu   s7, C_ROWS(s3)
    sll   v1, v0, 5
    sll   v0, v0, 4
    addu  v0, v0, v1
    addu  s4, s1, v0            ; s4 = pixel
    li    s3, 16
@@column:
    sltu  v0, s5, s6
    beqz  v0, @@outside
    lw    a1, S_LETTERS(s2)
    mult  s5, s7
    move  a0, s4
    move  a2, s7
    mflo  v0
    jal   mix_run
    addu  a1, a1, v0
@@outside:
    addiu s3, s3, -1
    addiu s5, s5, 1
    bnez  s3, @@column
    addiu s4, s4, 3
@@end:
    lw    ra, 0x1C(sp)
    addiu sp, sp, 0x20
    jr    ra
    nop

; ---- draw_layer(a0 = offset of the layer's 20 strips in the card, a1 = routine for a span; s0 to s3 as in draw_card)
; The routine gets s4 = first pixel of its column and s6 = the span, and moves s6 to the next one.
draw_layer:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    sll   v0, s0, 1
    addu  v0, v0, a0
    addu  v0, v0, s3
    lhu   s6, 0(v0)
    sw    a1, 0x10(sp)
    addu  s6, s6, s3
    move  s4, s1
    li    s5, 16
@@column:
    lbu   s7, 0(s6)             ; s7 = spans
    addiu s6, s6, 1
    beqz  s7, @@next
    nop
@@span:
    lw    v0, 0x10(sp)
    addiu s7, s7, -1
    jalr  v0
    nop
    bnez  s7, @@span
    nop
@@next:
    addiu s5, s5, -1
    bnez  s5, @@column
    addiu s4, s4, 3
    lw    ra, 0x14(sp)
    addiu sp, sp, 0x18
    jr    ra
    nop

.macro bound,channel            ; a1 = pixel, v0 = its new level (low byte), t8 = FAST: stores it, between LEAST and the old + SPARE
    lbu   v1, channel(a1)
    andi  v0, v0, 0xFF
    addu  a0, v1, t8
    lbu   a0, LEAST(a0)
    addiu v1, v1, SPARE
    sltu  t0, v0, a0
    beqz  t0, @@high
    sltu  t0, v1, v0
    b     @@set
    move  v0, a0
@@high:
    beqz  t0, @@set
    nop
    move  v0, v1
@@set:
    sb    v0, channel(a1)
.endmacro

fill_span:
    lbu   t0, 0(s6)             ; first row of the run
    lbu   t1, 1(s6)             ; rows
    lbu   t2, 2(s6)             ; row of the run where the filling starts
    lbu   t3, 3(s6)             ; rows to fill
    sll   v0, t0, 5
    sll   v1, t0, 4
    addu  v0, v0, v1
    addu  a0, s4, v0            ; a0 = first pixel of the run
    lhu   t4, C_FLAT(s3)
    sll   v0, t2, 5
    sll   v1, t2, 4
    addu  v0, v0, v1
    addu  a1, a0, v0            ; a1 = first pixel to fill
    beqz  t4, @@lines
    addiu s6, s6, 4
    lbu   t0, S_CORNER(s2)
    lbu   t1, S_CORNER + 1(s2)
    lbu   t2, S_CORNER + 2(s2)
@@flat:
    sb    t0, 0(a1)
    sb    t1, 1(a1)
    sb    t2, 2(a1)
    addiu t3, t3, -1
    bnez  t3, @@flat
    addiu a1, a1, STRIP
    jr    ra
    nop
@@lines:                        ; from the pixel above the run straight to the pixel below it
    addiu v0, t1, 1
    lui   v1, 1
    div   v1, v0
    sll   v0, t1, 5
    sll   v1, t1, 4
    addu  v0, v0, v1
    addu  a2, a0, v0            ; a2 = the pixel below
    lbu   t4, -STRIP(a0)
    lbu   t5, -STRIP + 1(a0)
    lbu   t6, -STRIP + 2(a0)
    lbu   t7, 0(a2)
    lbu   t8, 1(a2)
    lbu   t9, 2(a2)
    subu  t7, t7, t4
    subu  t8, t8, t5
    subu  t9, t9, t6
    addiu t2, t2, 1
    mflo  t0                    ; t0 = 0x10000 / (rows + 1)
    sll   t4, t4, 8             ; all colours 8.8; blue in the upper half of red's register: red never gets under 0 or
    ori   t4, t4, 0x80          ; over 255, so nothing is carried over in the end
    mult  t7, t0
    sll   t6, t6, 24
    lui   v1, 0x0080
    addu  t6, t6, v1
    addu  t6, t6, t4            ; t6 = red and blue
    mflo  t7
    sra   t7, t7, 8
    sll   t5, t5, 8
    mult  t9, t0
    ori   t5, t5, 0x80          ; t5 = green
    nop
    mflo  t9
    sra   t9, t9, 8
    sll   t9, t9, 16
    mult  t8, t0
    addu  t7, t7, t9            ; t7 = change of red and blue a row
    nop
    mflo  t9
    sra   t9, t9, 8             ; t9 = of green
    nop
    mult  t7, t2
    nop
    nop
    mflo  v0
    addu  t6, t6, v0
    nop
    mult  t9, t2
    nop
    nop
    lhu   v1, C_LETTERS(s3)
    mflo  v0
    addu  t5, t5, v0
    bnez  v1, @@bounded
    lui   t8, hi(FAST)
@@down:
    srl   v0, t6, 8
    sb    v0, 0(a1)
    srl   v0, t6, 24
    sb    v0, 2(a1)
    srl   v0, t5, 8
    sb    v0, 1(a1)
    addu  t6, t6, t7
    addiu t3, t3, -1
    addu  t5, t5, t9
    bnez  t3, @@down
    addiu a1, a1, STRIP
    jr    ra
    nop
@@bounded:                      ; letters: no further than their white can have changed the pixel
    srl   v0, t6, 8
    bound 0
    srl   v0, t5, 8
    bound 1
    srl   v0, t6, 24
    bound 2
    addu  t6, t6, t7
    addiu t3, t3, -1
    addu  t5, t5, t9
    bnez  t3, @@bounded
    addiu a1, a1, STRIP
    jr    ra
    nop

undo_span:                      ; takes the Japanese logo out of the mixture
    lbu   v0, 0(s6)
    lbu   a2, 1(s6)
    sll   v1, v0, 5
    sll   v0, v0, 4
    addu  v0, v0, v1
    addu  a0, s4, v0
    addiu s6, s6, 2
    lw    t9, S_UNDO(s2)
    lui   t8, hi(FAST)
@@pixel:
    lbu   v0, 0(s6)
    lbu   t3, 0(a0)
    lbu   t4, 2(a0)
    lbu   t5, 1(a0)
    sll   v0, v0, 2
    addu  v0, v0, t8
    sll   t4, t4, 16
    or    t3, t3, t4
    multu t9, t3                ; red and blue at once: neither reaches 65536
    lbu   t0, UNDO(v0)
    lbu   t1, UNDO + 1(v0)
    lbu   t2, UNDO + 2(v0)
    addiu s6, s6, 1
    mflo  t3
    andi  t6, t3, 0xFFFF
    srl   t6, t6, 7
    multu t9, t5
    subu  t6, t6, t0
    srl   t4, t3, 23
    subu  t4, t4, t2
    or    v0, t6, t4
    mflo  t5
    srl   t5, t5, 7
    subu  t5, t5, t1
    or    v0, v0, t5
    sltiu v0, v0, 256
    beqz  v0, @@limit           ; one of them is under 0 or over 255
    addiu a2, a2, -1
@@store:
    sb    t6, 0(a0)
    sb    t5, 1(a0)
    sb    t4, 2(a0)
    bnez  a2, @@pixel
    addiu a0, a0, STRIP
    jr    ra
    nop
@@limit:
    sltiu v0, t6, 256
    bnez  v0, @@red
    nor   v0, t6, zero          ; under 0: 0, over 255: 255
    sra   t6, v0, 31
@@red:
    sltiu v0, t4, 256
    bnez  v0, @@blue
    nor   v0, t4, zero
    sra   t4, v0, 31
@@blue:
    sltiu v0, t5, 256
    bnez  v0, @@store
    nor   v0, t5, zero
    b     @@store
    sra   t5, v0, 31

.macro mix_pixel                ; a0 = pixel, t0, t1, t3 = r, g, b to add, t2 = share, t9 = 0x00FF00FF; counts a2 down
    lbu   t4, 0(a0)
    lbu   t6, 2(a0)
    lbu   t5, 1(a0)
    sll   t6, t6, 16
    or    t4, t4, t6
    multu t2, t4                ; red and blue at once: neither reaches 65536
    sll   t3, t3, 16
    or    t0, t0, t3
    addiu a2, a2, -1
    mflo  t4
    srl   t4, t4, 8
    and   t4, t4, t9
    multu t2, t5
    addu  t4, t4, t0            ; neither gets over 255
    sb    t4, 0(a0)
    srl   t4, t4, 16
    sb    t4, 2(a0)
    mflo  t5
    srl   t5, t5, 8
    addu  t5, t5, t1
    sb    t5, 1(a0)
.endmacro

mix_span:
    lbu   v0, 0(s6)
    lbu   a2, 1(s6)
    sll   v1, v0, 5
    sll   v0, v0, 4
    addu  v0, v0, v1
    addu  a0, s4, v0
    addiu a1, s6, 2
    addu  s6, a1, a2
    lui   t8, hi(FAST)
    li    t9, 0x00FF00FF
@@pixel:                        ; mix_run's loop for code 0 left out: there is none in a span
    lbu   v0, 0(a1)
    addiu a1, a1, 1
    addu  v0, v0, t8
    lbu   t2, SHARE(v0)
    lbu   t0, RED(v0)
    lbu   t1, GREEN(v0)
    bnez  t2, @@mix
    lbu   t3, BLUE(v0)
    addiu a2, a2, -1
    sb    t0, 0(a0)             ; solid
    sb    t1, 1(a0)
    sb    t3, 2(a0)
    bnez  a2, @@pixel
    addiu a0, a0, STRIP
    jr    ra
    nop
@@mix:
    mix_pixel
    bnez  a2, @@pixel
    addiu a0, a0, STRIP
    jr    ra
    nop

; mix_run(a0 = pixel, a1 = codes, a2 = their number): pixels down a column. Code 0: nothing
mix_run:
    lui   t8, hi(FAST)
    li    t9, 0x00FF00FF
@@pixel:
    lbu   v0, 0(a1)
    addiu a1, a1, 1
    beqz  v0, @@next
    addu  v0, v0, t8
    lbu   t2, SHARE(v0)
    lbu   t0, RED(v0)
    lbu   t1, GREEN(v0)
    bnez  t2, @@mix
    lbu   t3, BLUE(v0)
    sb    t0, 0(a0)             ; solid
    sb    t1, 1(a0)
    b     @@next
    sb    t3, 2(a0)
@@mix:
    mix_pixel
    bnez  a2, @@pixel
    addiu a0, a0, STRIP
    jr    ra
    nop
@@next:
    addiu a2, a2, -1
    bnez  a2, @@pixel
    addiu a0, a0, STRIP
    jr    ra
    nop
