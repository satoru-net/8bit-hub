;;;=========================================================================;;;
;;; Copyright 2022 Matthew D. Steele <mdsteele@alum.mit.edu>                ;;;
;;;                                                                         ;;;
;;; This file is part of Annalog.                                           ;;;
;;;                                                                         ;;;
;;; Annalog is free software: you can redistribute it and/or modify it      ;;;
;;; under the terms of the GNU General Public License as published by the   ;;;
;;; Free Software Foundation, either version 3 of the License, or (at your  ;;;
;;; option) any later version.                                              ;;;
;;;                                                                         ;;;
;;; Annalog is distributed in the hope that it will be useful, but WITHOUT  ;;;
;;; ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or   ;;;
;;; FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License   ;;;
;;; for more details.                                                       ;;;
;;;                                                                         ;;;
;;; You should have received a copy of the GNU General Public License along ;;;
;;; with Annalog.  If not, see <http://www.gnu.org/licenses/>.              ;;;
;;;=========================================================================;;;

.INCLUDE "cpu.inc"
.INCLUDE "dialog.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"

.IMPORT DataA_Text0En_Strings_u8_arr2_arr
.IMPORT DataA_Text0Ja_Strings_u8_arr2_arr
.IMPORT DataA_Text0Jx_Strings_u8_arr2_arr
.IMPORT DataA_Text0Ej_Strings_u8_arr2_arr
.IMPORT DataA_Text1En_Strings_u8_arr2_arr
.IMPORT DataA_Text1Ja_Strings_u8_arr2_arr
.IMPORT DataA_Text1Jx_Strings_u8_arr2_arr
.IMPORT DataA_Text1Ej_Strings_u8_arr2_arr
.IMPORT DataA_Text2En_Strings_u8_arr2_arr
.IMPORT DataA_Text2Ja_Strings_u8_arr2_arr
.IMPORT DataA_Text2Jx_Strings_u8_arr2_arr
.IMPORT DataA_Text2Ej_Strings_u8_arr2_arr
.IMPORT Ram_DialogText_u8_arr
.IMPORTZP Zp_LangCode_u8
.IMPORTZP Zp_LangWhole_u8

;;;=========================================================================;;;

;;; (Settings version) The text labels (e.g. DataA_Text0_Foo_Page1_u8_arr)
;;; point to four addresses: the Japanese text, the original English text, the
;;; Japanese text with the original instruction names, and the original English
;;; text with Japanese instruction names.  The text itself is
;;; in the PRGA bank (table bank number) | kTextBank*.
kTextBankJa = $20
kTextBankEn = $28
kTextBankJx = $30
kTextBankEj = $38

.MACRO check_text_bank NUM, SUFFIX, MASK
    .scope
    _sym := .ident(.sprintf("DataA_Text%d%s_Strings_u8_arr2_arr", NUM, SUFFIX))
    .assert _sym = $a000, error
    .assert .bank(_sym) = (MASK | (NUM * 2 + 1)), error
    .endscope
.ENDMACRO
.REPEAT 3, num
    check_text_bank num, "Ja", kTextBankJa
    check_text_bank num, "En", kTextBankEn
    check_text_bank num, "Jx", kTextBankJx
    check_text_bank num, "Ej", kTextBankEj
.ENDREPEAT

;;;=========================================================================;;;

.SEGMENT "PRG8"

;;; Given the bank/pointer returned by FuncA_Dialog_GetNextDialogTextPointer,
;;; switches the PRGA bank and decompresses the dialog text into
;;; Ram_DialogText_u8_arr.
;;; @param T2 The PRGA bank that contains the compressed dialog text.
;;; @param T1T0 A pointer to the start of the compressed dialog text.
.EXPORT FuncM_CopyDialogText
.PROC FuncM_CopyDialogText
    main_prga T2
    ;; (Settings version) Choose the text for the current language setting.
    ldy #0  ; byte offset into the address table
    ldx #kTextBankJa
    bit Zp_LangWhole_u8
    bmi @original
    bit Zp_LangCode_u8
    bpl @setPointer
    ldy #4  ; byte offset into the address table
    ldx #kTextBankJx
    bne @setPointer  ; unconditional
    @original:
    ldy #2  ; byte offset into the address table
    ldx #kTextBankEn
    bit Zp_LangCode_u8
    bmi @setPointer
    ldy #6  ; byte offset into the address table
    ldx #kTextBankEj
    @setPointer:
    stx T3  ; text bank mask
    lda (T1T0), y
    tax  ; text pointer (lo)
    iny
    lda (T1T0), y
    sta T1  ; text pointer (hi)
    stx T0  ; text pointer (lo)
    lda T2  ; table bank
    ora T3  ; text bank mask
    main_prga a
    ldy #0
    ldx #0
    beq @readChar  ; unconditional
    @writeChar:
    sta Ram_DialogText_u8_arr, x
    inx
    iny
    @readChar:
    lda (T1T0), y
    bmi @high
    ;; (Japanese version) $01-$19 are substring indices 61-85 ($1a, $1b, $1c
    ;; and $1d are the middle dot, the touten, the kuten and the katakana small "ya", tiles in the
    ;; window's CHR00 bank).
    beq @writeChar
    cmp #$1a
    bge @writeChar
    add #60
    bne @substring  ; unconditional
    @high:
    cmp #$c0  ; (Japanese version) $80-$bf are kana tiles
    blt @writeChar
    cmp #kDialogTextNewline
    beq @writeChar
    bge @finish
    and #$3f  ; $c0-$fc are substring indices 0-60
    @substring:
    mul #2
    sty T3  ; main string byte index
    tay  ; substring offset
    lda DataA_Text0Ja_Strings_u8_arr2_arr, y
    sta Ram_DialogText_u8_arr, x
    inx
    iny
    lda DataA_Text0Ja_Strings_u8_arr2_arr, y
    cmp #kDialogTextNewline + 1
    bge @finish
    sta Ram_DialogText_u8_arr, x
    inx
    ldy T3  ; main string byte index
    iny
    bne @readChar  ; unconditional
    @finish:
    sta Ram_DialogText_u8_arr, x
    rts
.ENDPROC

;;;=========================================================================;;;
