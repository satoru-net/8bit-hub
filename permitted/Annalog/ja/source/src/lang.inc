;;;=========================================================================;;;
;;; (Settings version) Language settings for the Japanese version of Annalog. ;;;
;;; Annalog is Copyright 2022 Matthew D. Steele, GNU GPL v3 or later.         ;;;
;;;=========================================================================;;;

;;; The value of the upper bits of Sram_Language_u8 when it is valid.
kLangMagic     = %10100100
kLangMagicMask = %11111100

;;; The lower bits of Sram_Language_u8.
.SCOPE bLang
    WholeOriginal = %00000001  ; everything is in the original English
    CodeOriginal  = %00000010  ; instruction names are the original ones
.ENDSCOPE

;;;=========================================================================;;;
