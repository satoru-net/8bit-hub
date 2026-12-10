PYTHON ?= python3

.PHONY: all test preview audio clean
all:
	$(PYTHON) tools/build.py

test: all
	$(PYTHON) tools/music_test.py
	$(PYTHON) tools/smoke_test.py

preview:
	$(PYTHON) tools/gen_assets.py
	$(PYTHON) tools/render_preview.py

audio:
	$(PYTHON) tools/render_audio_preview.py -o build/soundtrack-preview.wav --split-dir build/audio-preview

clean:
	rm -f build/prg.bin build/void-lancer.nes build/SHA256SUMS.txt
