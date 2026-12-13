# Shiru さんの NES ゲーム 4 本 日本語版 (非公式)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

NES の ゲーム **Zooming Secretary**・**Chase**・**Lawn Mower**・**Lan Master** の 文字を、かなの 日本語に した 版です。

- 元の ゲーム: 作者 **Shiru** さん。Zooming Secretary は **Alexei Bespalko (PinWizz)** さんと **Shiru** さん
  - 作者の サイト: https://shiru.untergrund.net/software.shtml
  - 作者が 元の ゲームに つけた ライセンス: Zooming Secretary は CC BY、ほかの 3 本は パブリックドメイン ([`LICENSE`](LICENSE))
- この 日本語版は、Shiru さんから 2026-12-13 に メールで 翻訳の 許可を もらって 公開して います。元の 作者とは 関係の ない、非公式の 訳です。

## 元の ソース

元の ソースと ROM は、この リポジトリには **置いて いません**。作者の サイトを 見て ください。

- https://shiru.untergrund.net/software.shtml

下の 説明に 出て くる [`original/`](original/) は、元の ROM 4 本を 下の 名前で 手もとに 置いた フォルダの ことです。

## 中身

| ゲーム | 元の ROM (md5) | 日本語版の ROM (md5) | 遊ぶ |
|---|---|---|---|
| Zooming Secretary | `original/zooming_secretary.nes` (`c639bd1a3bec2cf6e995c3c0a795fb69`) | `ja/zooming_secretary_ja.nes` (`0b827572c29ce11824c2be1c0ebf1121`) | https://8bit-hub.satoru.net/run/zooming_secretary_ja |
| Chase | `original/chase.nes` (`012ee9519970ea1b531c18960c58260e`) | `ja/chase_ja.nes` (`44e70371561ad7d46e9599fd322badff`) | https://8bit-hub.satoru.net/run/chase_ja |
| Lawn Mower | `original/lawn_mower.nes` (`7bb697f710354e1fd9a3a7a91135b461`) | `ja/lawn_mower_ja.nes` (`e1644e5792c4f50ab380b0a3a033d595`) | https://8bit-hub.satoru.net/run/lawn_mower_ja |
| Lan Master | `original/lan_master.nes` (`84c63d46b8da0537f2481f69a06e5197`) | `ja/lan_master_ja.nes` (`db32634e62f585a55697d26efa056380`) | https://8bit-hub.satoru.net/run/lan_master_ja |

ROM の ファイルは この リポジトリに 入れて いません。

| 場所 | 何か |
|---|---|
| [`original/`](original/) | ここには 作者の サイトへの リンクだけ |
| [`ja/shiru_ja.py`](ja/shiru_ja.py) | Zooming Secretary・Lan Master・Lawn Mower の 日本語版を 作る スクリプト |
| [`ja/chase_ja.py`](ja/chase_ja.py) | Chase の 日本語版を 作る スクリプト |
| [`ja/font.json`](ja/font.json) | 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/shiru_ja.py original ja/font.json ja
python3 ja/chase_ja.py original/chase.nes ja/font.json ja/chase_ja.nes
```

ROM の 中の 文字の 部分 (文・文字の 画面・文字の タイル) だけを 書きかえます。ゲームの 動きは 変えて いません。元の ROM が ちがう 版だったり、文が 見つからなかったり すると 止まります。

題の 絵、作者の 名前、「BGM」と、Lan Master の さいごの 画面で パソコンを ならべて かいた「WELL DONE」は 元の まま です。

## 訳した 文

| ゲーム | 元 (英語) | 日本語 |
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

## ライセンス

Zooming Secretary は **CC BY** で、日本語版も CC BY です。Chase・Lawn Mower・Lan Master は **パブリックドメイン** で、日本語版も パブリックドメインです。[`LICENSE`](LICENSE) を 見て ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
