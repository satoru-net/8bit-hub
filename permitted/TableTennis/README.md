# 8-Bit Table Tennis CPU たいせん版 (非公式の 改造・しさく)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の 2 人用 ピンポン ゲーム **8-Bit Table Tennis** を、1 人で CPU と あそべる ように した **非公式の 改造** です。
まだ ためしの 版です。

- 元の ゲーム: **8-Bit Table Tennis** — 作者 **Michael Billington** さん
  - ソース: https://github.com/mike42/8bit-table-tennis
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 改造は 作者が 作った ものでは ありません。作者の Michael Billington さんに 許可を頂いています (2026-12-09)。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd](https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd) (日本語版などを 作る ときに 使った 版、2026-07-12)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/mike42/8bit-table-tennis original
    git -C original checkout 21dae94d845ee527ebe40a42e41f8a0a0c8f25dd

元の ROM (md5 `be098f06a6f4e428b7bcc06b077a6922`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/table_tennis.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `21dae94`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/table_tennis.nes` (md5 above).

## あそびかた

- 題の 画面で SELECT か 上下・左右で えらぶ: `VS: < CPU EASY >` → `CPU NORMAL` → `CPU HARD` → `2 PLAYERS` (はじめは CPU NORMAL)。START で はじまる
- プレイヤー 1 (左) は 元の まま。上下で うごく、A で サーブ
- CPU の とき: プレイヤー 2 (右) は CPU が うごかす。コントローラー 2 を おすと、その 試合は 人の 2 人用に かわる (題に もどると また CPU)
- 2 PLAYERS の とき: CPU は うごかない。元の ゲームと 同じ 2 人用 (プレイヤー 2 は コントローラー 2、サーブも A)
- ゲームの 上の 右の 名前は、CPU が うごかす 間は 「CPU」、2 人用と 人に かわった あとは 元の 「PLAYER 2」
- 音 (元の ゲームには 音が ない): ラケットに 当たると 「ポッ」、上下の かべで 「チッ」、点が 入ると 短い 3 音 (プレイヤー 1 は 上がる、右は 下がる)。
  ゲームの 間は BGM が くりかえし 鳴る (題では 鳴らない)

## BGM

**グリーグ 「山の 魔王の 宮殿にて」** (エドヴァルド・グリーグ、劇の 音楽 「ペール・ギュント」 より、1875 年)。
作曲者は 1907 年に なくなって いて、曲は **パブリックドメイン** です。この 版の ために 16 小節に 短く 書きなおしました
(メロディは 矩形波 1、ベースは 三角波。効果音は 矩形波 2 と ノイズ なので メロディを 切りません)。
- 11 点 とった ほうの かち (元の まま)

## タッチ (スマホ・タブレット、8BIT-HUB だけ)

8BIT-HUB (8bit-hub.satoru.net) の 仮想の 部品を 使って、指でも あそべます。

- 題の 画面で タップすると はじまる。指を 上下に なぞると 相手を えらぶ (24 ドット ごとに 1 つ)
- 試合が はじまると 画面を 固定する (CPU の ときは 1 人用、2 PLAYERS は 左右 2 人用)。右上の ✕ で もとの ページに もどる。題に もどると 固定を やめる
- 指を おいた がわの ラケットが、指の 高さへ ふつうの 速さ (3 ドット/フレーム) で 動く。タップで サーブ (A)
- CPU の とき: 画面 ぜんぶが プレイヤー 1。右の ラケットは CPU の まま
- 2 PLAYERS の とき: 画面の 左半分が プレイヤー 1、右半分が プレイヤー 2。2 人 同時に さわれる
- コントローラー・キーボードの あそびかたは 前と 同じ です

| 強さ | ラケットの 速さ | おくれ | うごきだす 場所 | ねらいの ずれ |
|---|---|---|---|---|
| EASY | 1 ドット/フレーム | 16 フレーム | ボールが x 96 を こえて から | ±16 ドット |
| NORMAL | 1.375 ドット/フレーム | 12 フレーム | x 128 | ±16 ドット |
| HARD | 3 ドット/フレーム (人と 同じ) | 3 フレーム | ボールが 向かって きたら すぐ | -30〜+26 ドット (ほとんどは ±16 いない、32 回に 2 回 くらい 大きく ずれる) |

人の ラケットは 3 ドット/フレーム、ボールは よこ 2・たて 1 ドット/フレームです。

EASY と NORMAL は ボールの 少し 前の 高さを おいかけます。HARD は 先よみ です: ボールが CPU へ 向かって 3 フレームめに、上下の かべの はね返りも 入れて 右はしに 来る 高さを 計算し、すぐ そこへ 動いて 待ちます。

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `21dae94` を そのまま)。ライセンスは `original/LICENSE` |
| `original/table_tennis.nes` (ここには ありません) | 元の ROM (GitHub の リリース v1.0 と 同じ もの) |
| `cpu/table_tennis_cpu.nes` | CPU たいせん版の ROM |
| `cpu/table_tennis_cpu.py` | 元の ROM から CPU たいせん版を 作る スクリプト |

## 作り方

```
python3 cpu/table_tennis_cpu.py cpu/table_tennis_cpu.nes
```

元の ROM (`original/table_tennis.nes`、md5 `be098f06a6f4e428b7bcc06b077a6922`) に 小さな コードを 足します。
ボールの 動き・点の 数え方は 変えて いません。

- ゲームの ループで コントローラー 2 を 読む ところ (`jsr gamepad_poll_player2`、$8212) を、PRG の 空き ($87A0〜) の 新しい 手続きに 向ける。
  コントローラー 2 が 何も して いなければ、CPU が 右の ラケットを うごかし、CPU の サーブでは 少し 待って A を おす
- 題の 画面で コントローラー 2 を 読む ところ ($81C5) も 新しい 手続きに 向けて、CPU の 強さか 2 人用を えらび、`VS: < CPU NORMAL >` を 書く
- ゲームの 上の 帯の 右の 名前 (1 行め 24〜31 列) を 毎 フレーム 「     CPU」か 「PLAYER 2」で 書きなおす (CPU は 右 そろえ、のこりは 空白)
- 「:」「<」「>」の 字は 背景の 空き タイル ($5D〜$5F) に 描く
- 音の 小さな ドライバと 曲・効果音の 表を 足す (1126 バイト)。ゲームと 題の 手続きから 毎 フレーム 呼ぶ
- タッチ: 題と ゲームの 手続きから 8BIT-HUB の 部品を 読む (下の 表)。$4018・$4019 に 引数、$401C に 命令、答えは $401D (下位)・$401E (上位)
- 新しい RAM は $0700〜$074C (元は つかって いない)

| 命令 ($401C) | 何か |
|---|---|
| 25 | 画面の 固定 (引数 0 しない・1 1 人用・2 2 人用)。試合の はじめと 題に もどった ときに 書く |
| 27・28 | 左・右 半分の 指の y (0〜239)、指が なければ -1 ($FFFF) |
| 29・30 | 左・右 半分を さわった 回数 (読むと 0 に もどる) |

部品の ない ゲーム機 (ほかの サイトの JSNES、ほかの エミュレータ、本物) では、$4018〜$401E に 書いても 何も おきず、読むと 0 や でたらめな 値に なります。
そこで、一度 -1 ($FFFF) が 返る までは 「部品が ない」 と みなして 指も タップも 見ません。0〜239 で ない 値も 「指なし」 です。
だから 部品が ない ところでも 前と まったく 同じに 動きます。

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。

---

# 8-Bit Table Tennis — VS CPU version (unofficial mod, prototype)

An **unofficial** mod of the 2-player NES game **8-Bit Table Tennis** by **Michael Billington**
(https://github.com/mike42/8bit-table-tennis, MIT license) that lets one person play against the CPU.
It is not made by or affiliated with the author, and is published with the kind permission of the author, Michael Billington (2026-12-09).

- On the title screen, SELECT / Up / Down / Left / Right cycle `VS: < CPU EASY >`, `CPU NORMAL`, `CPU HARD`, `2 PLAYERS`
  (wraps both ways; default CPU NORMAL). START begins.
- Player 1 (left) plays as before. In the CPU modes the CPU moves player 2 (right) and serves after a short wait;
  pressing anything on controller 2 hands player 2 to a human for the rest of that game.
- In 2 PLAYERS the CPU is fully off: player 2 uses controller 2 exactly as in the original, including serving.
- Sound (the original has none): a short "pok" on pulse 2 when the ball hits a paddle, a noise tick on the top/bottom walls,
  and a 3-note jingle on pulse 2 for each point (rising for player 1, falling for the right side).
  BGM loops during play (not on the title): **In the Hall of the Mountain King** by **Edvard Grieg**, from *Peer Gynt* (1875),
  public domain (Grieg died in 1907), arranged as a 16-bar loop on pulse 1 (melody) and triangle (bass), so the sound effects never cut the melody.
  The tiny driver plus note/SFX tables take 1126 bytes; the whole patch (with touch) is $87A0–$90A9 (2314 bytes) and RAM $0700–$074C.
- The in-game header shows "CPU" (right-aligned, rest blanked) while the CPU plays, and the original "PLAYER 2" in 2P mode or after a takeover.
- Levels: EASY 1 px/frame, 16-frame lag, reacts after ball x ≥ 96; NORMAL 1.375 px/frame, 12 frames, x ≥ 128;
  both aim with a random ±16 px error and follow the (delayed) ball. HARD moves at 3 px/frame (same as a human) and predicts:
  3 frames after the ball starts heading toward it, it computes where the ball will reach the right edge (including wall bounces)
  and snaps there. Its aim error is picked from a 32-entry table: mostly within ±16 px, but 2 of 32 entries (+26, −30) are big enough to miss.
- Touch (phones and tablets, 8BIT-HUB only): uses the virtual parts of 8BIT-HUB (8bit-hub.satoru.net).
  On the title, a tap starts the game and sliding a finger up or down changes the choice (one step per 24 px).
  When a game starts the ROM asks the page to lock the screen (`touch.lock(1)` in the CPU modes, `touch.lock(2)` in 2 PLAYERS)
  and unlocks it on the title (`touch.lock(0)`); the ✕ at the top right also unlocks.
  The paddle on a finger's side moves toward the finger's height at normal paddle speed (3 px/frame), as if Up or Down were held; a tap is A (serve).
  In the CPU modes the whole screen is player 1 and right-side touches are ignored; in 2 PLAYERS the left half is player 1 and the right half is player 2, both at once.
  Ports: write the argument to `$4018`/`$4019` and the command to `$401C`, read the answer from `$401D`/`$401E`.
  Commands: 25 lock (0/1/2), 27/28 finger Y on the left/right half (0–239, or −1 = $FFFF for none), 29/30 taps on the left/right half since the last read.
  Without these ports (JSNES on other sites, other emulators, hardware) the writes do nothing and reads return 0 or open-bus junk,
  so the ROM ignores touch until it has read −1 at least once, and treats any Y outside 0–239 as no finger. Controller and keyboard play are unchanged.
- `original/` (not included here) holds the author's source at the latest commit (`21dae94`) and the original ROM (same as release v1.0).
- `cpu/table_tennis_cpu.py` patches the original ROM byte-for-byte into `cpu/table_tennis_cpu.nes`:
  it redirects the two `jsr gamepad_poll_player2` calls ($81C5 title, $8212 game) to new code at $87A0,
  adds `:` `<` `>` glyphs in unused background tiles $5D–$5F, and uses RAM $0700–$074C. Ball physics and scoring are unchanged.
