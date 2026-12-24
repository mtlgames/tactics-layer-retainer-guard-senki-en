; hooks.s: the code this translation adds. tools/engine.py fills in {names}, assembles it with keystone and puts it at the
; start of the block it loads at the bottom of the heap. Notes: docs/re/engine.md.
; keystone wants plain labels (no numeric ones) and no "ldr r0, =x": constants sit in the pool at the end.

; ---- entry table: the patched instructions branch here, so the code below may move ----
    b typed_adv
    b skip_adv
    b box_adv
    b draw_entry
    b plate_in
    b plate_fill
    b widen
    b narrow

; ---- name entry: the editor works on full-width letters, two bytes a cell; everything else gets half-width names ----
; opening it: half-width r1 to full-width r0. A name with more letters than the editor has cells opens empty.
widen:
    ldrb r2, [r1]
    cmp r2, #0x80
    bhs widen_copy
    push {{r4, lr}}
    mov r4, r0
    mov r12, #0
widen_next:
    ldrb r2, [r1], #1
    cmp r2, #0
    beq widen_end
    cmp r12, #20
    beq widen_long
    add r12, r12, #2
    ldr r3, lit_wide
    sub r2, r2, #0x20
    add r3, r3, r2, lsl #1
    ldrb r2, [r3]
    strb r2, [r0], #1
    ldrb r2, [r3, #1]
    strb r2, [r0], #1
    b widen_next
widen_end:
    mov r2, #0
    strb r2, [r0]
    strb r2, [r0, #1]
    pop {{r4, pc}}
widen_long:
    mov r2, #0
widen_wipe:
    strb r2, [r0, #-1]!
    cmp r0, r4
    bhi widen_wipe
    pop {{r4, pc}}
widen_copy:
    b {STRCPY}

; confirming it: full-width r1 to half-width r0, a character without a half-width form left out, no spaces at the end
narrow:
    push {{r4, r5, lr}}
    mov r5, r0
narrow_next:
    ldrb r2, [r1], #1
    cmp r2, #0
    beq narrow_end
    ldrb r3, [r1], #1
    orr r2, r3, r2, lsl #8
    ldr r12, lit_wide
    mov r3, #0
narrow_find:
    ldrb r4, [r12], #1
    ldrb lr, [r12], #1
    orr r4, lr, r4, lsl #8
    cmp r4, r2
    addeq r4, r3, #0x20
    strbeq r4, [r0], #1
    beq narrow_next
    add r3, r3, #1
    cmp r3, #95
    blt narrow_find
    b narrow_next
narrow_end:
    cmp r0, r5
    beq narrow_close
    ldrb r2, [r0, #-1]
    cmp r2, #0x20
    subeq r0, r0, #1
    beq narrow_end
narrow_close:
    mov r2, #0
    strb r2, [r0]
    mov r0, r5
    pop {{r4, r5, pc}}

; ---- dialogue: the pen position counts pixels now, not bytes ----
; typed letter by letter (two boxes): r1 += width of the letter at sp. r0 and r2 stay.
typed_adv:
box_adv:
    ldrb r3, [sp]
    ldr r12, lit_widths
    ldrb r3, [r12, r3]
    add r1, r1, r3
    bx lr

; the whole line at once: r6 += width of the letter at sp+0x28
skip_adv:
    ldrb r3, [sp, #0x28]
    ldr r12, lit_widths
    ldrb r3, [r12, r3]
    add r6, r6, r3
    bx lr

; ---- every string the game draws passes here (NNS text canvas): put pool strings in place of their tokens ----
; at entry sp+0 = flags, sp+4 = the string
draw_entry:
    push {{r0, r1, r2, r3, lr}}
    ldr r1, [sp, #24]
    cmp r1, #0
    beq draw_go
    mov r0, r1
draw_scan:
    ldrb r2, [r0], #1
    cmp r2, #0
    beq draw_go
    cmp r2, #{TOKEN}
    bne draw_scan
    ldr r0, lit_line
    bl expand
    ldr r0, lit_line
    str r0, [sp, #24]
draw_go:
    pop {{r0, r1, r2, r3, lr}}
    push {{r4, r5, r6, r7, r8, lr}}
    b {DRAW_BODY}

; copy the string r1 to r0 with its tokens replaced. A token is {TOKEN} and two characters from 0x21 up.
expand:
    push {{r4, lr}}
expand_next:
    ldrb r2, [r1], #1
    cmp r2, #{TOKEN}
    beq expand_token
expand_put:
    strb r2, [r0], #1
    cmp r2, #0
    bne expand_next
    pop {{r4, pc}}
expand_token:
    ldrb r2, [r1]
    cmp r2, #0
    beq expand_put
    ldrb r3, [r1, #1]
    cmp r3, #0
    moveq r2, #0
    beq expand_put
    add r1, r1, #2
    sub r2, r2, #0x21
    sub r3, r3, #0x21
    mov r12, #94
    mla r4, r2, r12, r3
    ldr r3, lit_pool
    ldr r3, [r3, r4, lsl #2]
expand_copy:
    ldrb r2, [r3], #1
    cmp r2, #0
    beq expand_next
    strb r2, [r0], #1
    b expand_copy

; ---- name plates: ten sprites, one picture file per full-width character ----
; In place of the strncpy at the start: r0 = the ten characters to load, r1 = name, r2 = 21, r10 = plate object.
; A half-width name is drawn into the strip, and the ten characters become as many dummies as the strip needs.
plate_in:
    push {{r4, r5, r6, r7, r8, r9, r10, r11, lr}}
    mov r9, r0
    mov r4, r1
    ldr r5, lit_pitch
    mov r0, #0
    str r0, [r5]
    ldrb r0, [r4]
    cmp r0, #0
    beq plate_jp
    cmp r0, #0x80
    bhs plate_jp
    ldr r0, lit_line
    mov r1, r4
    bl expand
    ldrb r11, [r10, #0xd40]
    cmp r11, #16
    movhi r11, #16
; how many pixels this screen's plate has: by the caller, two frames up; the speaker plate comes from one place only
    ldr r1, [sp, #0x128]
    ldr r0, lit_speaker
    cmp r1, r0
    ldrne r1, [sp, #0x138]
    ldr r0, lit_limits
plate_limit:
    ldr r2, [r0], #4
    ldr r3, [r0], #4
    cmp r2, #0
    cmpne r2, r1
    bne plate_limit
; the high half: empty columns before the name
    ldr r5, lit_pitch
    lsr r1, r3, #16
    str r1, [r5, #8]
    bic r3, r3, r1, lsl #16
    add r1, r11, r11, lsl #2
    cmp r3, r1, lsl #1
    lslhi r3, r1, #1
    str r3, [r5, #4]
    ldr r8, lit_big
plate_draw:
    ldr r0, lit_strip
    mov r1, #0
    mov r2, #{STRIP_WORDS}
plate_clear:
    str r1, [r0], #4
    subs r2, r2, #1
    bne plate_clear
    ldr r6, lit_pitch
    ldr r6, [r6, #8]
    ldr r7, lit_line
plate_char:
    ldrb r0, [r7], #1
    cmp r0, #0
    beq plate_done
    sub r0, r0, #0x20
    cmp r0, #95
    bhs plate_char
    ldr r1, [r8, r0, lsl #2]
    lsr r2, r1, #24
    lsr r3, r1, #16
    ands r3, r3, #0xff
    addeq r6, r6, r2
    beq plate_char
    lsl r1, r1, #16
    add r1, r8, r1, lsr #16
    add r0, r6, r3
    cmp r0, #{STRIP_W}
    bhi plate_done
    ldr r12, lit_strip
    add r12, r12, r6
    mov lr, #16
plate_row:
    ldr r0, [r1], #4
    mov r5, r12
plate_px:
    cmp r0, #0
    beq plate_row_end
    and r3, r0, #3
    lsr r0, r0, #2
    ldrb r4, [r5]
    cmp r3, r4
    strbhi r3, [r5]
    add r5, r5, #1
    b plate_px
plate_row_end:
    add r12, r12, #{STRIP_W}
    subs lr, lr, #1
    bne plate_row
    add r6, r6, r2
    b plate_char
plate_done:
    add r6, r6, #1
; too wide: the bold letters instead of the plate's own, then the small ones
    ldr r0, lit_small
    cmp r8, r0
    beq plate_slots
    ldr r5, lit_pitch
    ldr r1, [r5, #4]
    cmp r6, r1
    bls plate_slots
    ldr r1, lit_big
    cmp r8, r1
    ldreq r8, lit_bold
    movne r8, r0
    b plate_draw
plate_slots:
    ldr r5, lit_pitch
    str r11, [r5]
    mov r0, r9
    mov r1, #0x82
    mov r2, #0x60
    mov r3, #10
plate_slot:
    strb r1, [r0], #1
    strb r2, [r0], #1
    subs r6, r6, r11
    ble plate_out
    subs r3, r3, #1
    bne plate_slot
plate_out:
    mov r0, r9
    pop {{r4, r5, r6, r7, r8, r9, r10, r11, pc}}
plate_jp:
    mov r0, r9
    mov r1, r4
    bl {STRNCPY}
    pop {{r4, r5, r6, r7, r8, r9, r10, r11, pc}}

; After the picture of sprite r6 is in RAM and before it goes to VRAM: its slice of the strip in place of the dummy.
plate_fill:
    ldr r0, lit_pitch
    ldr r3, [r0]
    cmp r3, #0
    beq plate_fill_out
    push {{r4, r5, r6, r7, r8, r9, r10, r11}}
    mov r1, #0xa0
    mul r0, r6, r1
    add r0, r0, r10
    ldr r0, [r0, #0x28]
    cmp r0, #0
    beq plate_fill_pop
    ldr r4, [r0, #0x14]
    ldr r5, lit_strip
    mul r1, r6, r3
    add r5, r5, r1
    ldr r11, lit_colours
    mov r7, #0
fill_tile:
    mov r8, #0
fill_row:
    lsr r0, r7, #1
    add r0, r8, r0, lsl #3
    mov r1, #{STRIP_W}
    mla r2, r0, r1, r5
    and r0, r7, #1
    lsl r0, r0, #3
    add r2, r2, r0
    rsb r9, r0, r3
    mov r1, #0
    mov r12, #0
fill_px:
    cmp r12, r9
    bge fill_store
    ldrb r0, [r2, r12]
    ldrb r0, [r11, r0]
    lsl r6, r12, #2
    orr r1, r1, r0, lsl r6
    add r12, r12, #1
    cmp r12, #8
    blt fill_px
fill_store:
    str r1, [r4], #4
    add r8, r8, #1
    cmp r8, #8
    blt fill_row
    add r7, r7, #1
    cmp r7, #4
    blt fill_tile
    sub r0, r4, #0x80
    mov r1, #0x80
    bl {FLUSH}
plate_fill_pop:
    pop {{r4, r5, r6, r7, r8, r9, r10, r11}}
plate_fill_out:
    b {PLATE_NEXT}

lit_widths:
    .word {WIDTHS}
lit_line:
    .word {LINE}
lit_pool:
    .word {POOL}
lit_pitch:
    .word {PITCH}
lit_strip:
    .word {STRIP}
lit_big:
    .word {BIG}
lit_bold:
    .word {BOLD}
lit_small:
    .word {SMALL}
lit_speaker:
    .word {SPEAKER}
lit_limits:
    .word {LIMITS}
lit_colours:
    .word {COLOURS}
lit_wide:
    .word {WIDE}
