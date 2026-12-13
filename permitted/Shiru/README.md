# Four NES games by Shiru — Japanese versions (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original authors.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the games, follow the license their authors chose ([`LICENSE`](LICENSE)).

Versions of the NES games **Zooming Secretary**, **Chase**, **Lawn Mower** and **Lan Master** with Japanese kana text.

- Original games: by **Shiru**. Zooming Secretary is by **Alexei Bespalko (PinWizz)** and **Shiru**
  - Author's site: https://shiru.untergrund.net/software.shtml
  - License chosen by the authors for the original games: CC BY for Zooming Secretary, public domain for the other three ([`LICENSE`](LICENSE))
- These Japanese versions are published with permission to translate from Shiru (by email, 2026-12-13). They are unofficial translations and are not affiliated with the original authors.

## Original source

The original source and ROMs are **not included here**. Please see the author's site:

- https://shiru.untergrund.net/software.shtml

Where this README says [`original/`](original/), it means a local folder holding the four original ROMs under the names below.

## Contents

| Game | Original ROM (md5) | Japanese ROM (md5) | Play |
|---|---|---|---|
| Zooming Secretary | `original/zooming_secretary.nes` (`c639bd1a3bec2cf6e995c3c0a795fb69`) | `ja/zooming_secretary_ja.nes` (`0b827572c29ce11824c2be1c0ebf1121`) | https://8bit-hub.satoru.net/run/zooming_secretary_ja |
| Chase | `original/chase.nes` (`012ee9519970ea1b531c18960c58260e`) | `ja/chase_ja.nes` (`44e70371561ad7d46e9599fd322badff`) | https://8bit-hub.satoru.net/run/chase_ja |
| Lawn Mower | `original/lawn_mower.nes` (`7bb697f710354e1fd9a3a7a91135b461`) | `ja/lawn_mower_ja.nes` (`e1644e5792c4f50ab380b0a3a033d595`) | https://8bit-hub.satoru.net/run/lawn_mower_ja |
| Lan Master | `original/lan_master.nes` (`84c63d46b8da0537f2481f69a06e5197`) | `ja/lan_master_ja.nes` (`db32634e62f585a55697d26efa056380`) | https://8bit-hub.satoru.net/run/lan_master_ja |

No ROM files are kept in this repository.

| Path | What it is |
|---|---|
| [`original/`](original/) | Only links to the author's site here |
| [`ja/shiru_ja.py`](ja/shiru_ja.py) | Script that makes the Japanese versions of Zooming Secretary, Lan Master and Lawn Mower |
| [`ja/chase_ja.py`](ja/chase_ja.py) | Script that makes the Japanese version of Chase |
| [`ja/font.json`](ja/font.json) | Glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/shiru_ja.py original ja/font.json ja
python3 ja/chase_ja.py original/chase.nes ja/font.json ja/chase_ja.nes
```

Only the text (strings, text screens and letter tiles) in the ROMs is rewritten. The gameplay is unchanged. The scripts check that each original is the expected version or stop when the text is not found.

Kept in the original language: the title logos, the author names, "BGM", and the "WELL DONE" drawn with computers on the last screen of Lan Master.

## Translated text

| Game | Original | Japanese |
|---|---|---|
| Zooming Secretary | PRESS START | スタートで はじめる |
| Zooming Secretary | DAY: / CALL: / MISS: | ひにち: / でんわ: / ミス: |
| Zooming Secretary | DREAM CALL: | ゆめ でんわ: |
| Zooming Secretary | YOU MISSED TOO MANY CALLS! | でんわに でなさすぎです! |
| Zooming Secretary | YOU ARE FIRED! | くびです! |
| Zooming Secretary | AND HIRED AGAIN! | でも また やとわれました! |
| Zooming Secretary | YOU DID A GREAT JOB! | よく がんばりました! |
| Zooming Secretary | NOW YOU CAN TAKE A REST! | では やすめます! |
| Chase | PRESS START | スタートを おしてね |
| Chase | ALL GEMS COLLECTED! | ほうせきを ぜんぶ とった! |
| Chase | LEVEL: / GEMS: / LIVES: | ステージ: / ほうせき: / のこり: |
| Lawn Mower | PRESS START | スタート |
| Lawn Mower | LAWN / FUEL / DONE | にわ / ガソリン / できた |
| Lawn Mower | LEVEL CLEAR! | クリア! |
| Lawn Mower | OUT OF FUEL! | ガソリンぎれ! |
| Lawn Mower | WELL DONE (flowers) | クリア |
| Lan Master | START / CODE / SOUND / BGM | スタート / コード / おと / BGM |
| Lan Master | LEVEL / DONE / TIME | ステージ / できた / じかん |
| Lan Master | RESUME / RESTART / MAIN MENU / CODE | つづける / やりなおす / メニューへ / コード |
| Lan Master | ALL CONNECTED! | ぜんぶ つながった! |
| Lan Master | TIME IS OUT! | じかんぎれ! |
| Lan Master | GAME OVER | ゲームオーバー |
| Lan Master | CONGRATULATIONS! | おめでとう! |
| Lan Master | YOU HAVE CONNECTED ALL THE COMPUTERS | ぜんぶの コンピューターが つながりました! |
| Lan Master | NOW YOU ARE THE LAN MASTER! | きみは LANマスターです! |
| Lan Master | THANK YOU FOR PLAYING! | あそんで くれて ありがとう! |

## License

Zooming Secretary is under **CC BY**, and the Japanese version is under CC BY too. Chase, Lawn Mower and Lan Master are in the **public domain**, and so are their Japanese versions. See [`LICENSE`](LICENSE).
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
