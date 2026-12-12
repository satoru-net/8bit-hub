# Linear Collision

> **著作権は 元の 作者に あります。作者は この ゲームを GNU GPL v3 で 公開して います。** GPL の 条件を 守れば、だれでも 使い、改造し、配る ことが できます (条件は `LICENSE`)。8BIT-HUB は、これに 条件を 足しません。GPL の 決まりに したがい、ソースを ここに 置いて います。
>
> **The copyright belongs to the original author, who released this game under the GNU GPL v3.** Anyone may use, modify and redistribute it under the terms of that license (`LICENSE`). 8BIT-HUB adds no further conditions. As the GPL requires, the source is kept here.

NES の めいろの アクション **Linear Collision** (Photon in a Gauntlet of Doom) の、作者の ソースです。8BIT-HUB では 元の ゲームを そのまま のせて います (日本語版は ありません)。

- 作者: **Bryan McClain** さん (ComprosoftCEO)
- 作者の GitHub: https://github.com/ComprosoftCEO/LinearCollision
- 遊ぶ: https://8bit-hub.satoru.net/run/linearcollision (8BIT-HUB)

## 中身

ROM の ファイル (`*.nes`) は この リポジトリに 入れて いません。元の ROM は 作者の GitHub の https://github.com/ComprosoftCEO/LinearCollision に `Main.nes` として 入って います。
ROM files (`*.nes`) are not kept in this repository. The original ROM is `Main.nes` in the author's GitHub (link above).

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `c8cb8af`、2018-01-21)。Windows の 実行ファイル (`*.exe`、組み立ての 道具など) だけ 外して います。要る ときは 作者の GitHub から 取って ください |
| `original/Main.nes` | 元の ROM (8BIT-HUB で 使って いる もの と 同じ、md5 `38c7e1e370d2ec0dad835154e873c9d9`) |
| `LICENSE` | GNU GPL v3 |

組み立てには NESASM 3.1 を 使います (`original/compile.sh`、`original/compile.bat`)。

---

# Linear Collision

The author's source of the NES maze action game **Linear Collision** by **Bryan McClain** (ComprosoftCEO), https://github.com/ComprosoftCEO/LinearCollision, GNU GPL v3. 8BIT-HUB runs the original ROM unmodified.

- `original/` is the source at the latest commit (`c8cb8af`, 2018-01-21). Only the Windows executables (`*.exe`: the assembler and helper tools) are left out; get them from the author's GitHub.
- `original/Main.nes` is byte-identical to the ROM used on 8BIT-HUB (md5 `38c7e1e370d2ec0dad835154e873c9d9`).
- Build with NESASM 3.1 (`original/compile.sh`).
