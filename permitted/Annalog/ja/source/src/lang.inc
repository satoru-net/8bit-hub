;;;=========================================================================;;;
;;; (Settings version) Language settings for the Japanese version of Annalog. ;;;
;;; Annalog is Copyright 2022 Matthew D. Steele, GNU GPL v3 or later.         ;;;
;;;=========================================================================;;;

;;; The value of the upper bits of Sram_Language_u8 when it is valid.
;;; (2026-12-16) Changed from %10101000 so that the easy rules become the
;;; default: saves with the previous magic keep their languages and get easy
;;; rules turned on.
kLangMagic     = %10110000
kPrevLangMagic = %10101000
;;; The value that earlier versions used.  In those versions, WholeOriginal meant
;;; that the instruction names were original too, whatever CodeOriginal was.
kOldLangMagic  = %10100000
kLangMagicMask = %11111000

;;; The lower bits of Sram_Language_u8.  Each bit is set if that part of the game
;;; is in the original English, or cleared if it is in Japanese.
.SCOPE bLang
    WholeOriginal = %00000001  ; everything but instruction names
    CodeOriginal  = %00000010  ; machine instruction names
    ;; (Easy version) Not a language: set if the easy machine rules are on.
    EasyRules     = %00000100
.ENDSCOPE

;;;=========================================================================;;;
