# Research instructions — nc-cubic

2026-12-31 / v138。

## 再開と研究の現在地

- 大川新之介・植田一石の共同研究。README 冒頭の共同研究表示を維持し、共同研究者による確認、著者決定、公開・投稿の合意を推測しない。共同研究の範囲・アクセス権を維持する。開始時と保存直前に main を確認する。
- 第一論文の正本は `papers/veronese-smoothing.tex` とそこから読む `papers/sections/determinant_*.tex`。独立に `latexmk papers/veronese-smoothing.tex` で組版できる。相対対角 `dsm:prop:smooth`、相対比較 `dsm:lem:window`、対角計算 `dsm:lem:sectors` と重複度 `dsm:thm:transversality`、同時平滑化 `dsm:thm:global`、標識付き比較 `dsm:prop:coordinates`・`dsm:thm:versal`、法線束と分類 `dsm:prop:normal`・`dsm:thm:contact`、標識の変更と同時平滑化の比較 `dsm:thm:unmarked`・`dsm:thm:many`、零切断に沿う形式分類 `dsm:thm:relative`・`dsm:thm:formal-classification`、代数族での実現 `dsm:thm:algebraization`・`dsm:thm:etale-degree` の順に依存を追う。§§12–13 の `dsm:thm:degree`・`dsm:thm:pencil` は方程式から直接示す。§14 の `dsm:lem:critical-orbit`・`dsm:lem:six-configurations`・`dsm:thm:critical` では、一般次数の Euler 数による記述、配置空間での符号商と節点の補正、四乗底変更後の単純解を分けて追う。§15 では `dsm:lem:frame-euler` の符号と三倍、`dsm:lem:euler-incidence` の七条件、`dsm:lem:double-line` の二中心、`dsm:lem:local-fourfold` の例外因子から `dsm:thm:exact-six` を追う。Fermat 上の枠数、一般次数、各束の特異値数を区別する。§16 は下三角の商の重みと交代和 `dsm:prop:seven-flag`、第三対角成分を戻す操作、`dsm:lem:seven-cube`・`dsm:lem:seven-zero` と二段の消去 `dsm:lem:seven-nilpotent`・`dsm:lem:seven-weighted` の順で確認する。§17 で `dsm:lem:seven-rules` の二単項式と境界変数、階数一の重み付き直線とその一点の差、`dsm:lem:seven-fixed` の被覆次数、`dsm:thm:exact-seven` の四倍した表を確認する。`notes/polar-flag.md` に二・三次元の別計算を置く。七変数の次数の別の二つの分解は `notes/polar-fivefold.md`・`notes/polar-ranks.md`。後者の三次元の項は二点の衝突と二本の直線の順序の係数を確認する。二つの分解の途中の数を足さない。`notes/polar-localization.md` の個別の Euler 数と積の積分を分け、二重直線での二つの例外点、局所公式1と3の無限遠点を確認する。`notes/fivefold-audit.md` を参照。`notes/contact-cubic.md` は全モジュライでの別証明。半安定モデル上の指定核の延長と高次自己同型の分類を含めない。
- 超曲面 Torelli 稿は `papers/cubic-torelli.tex` と `papers/sections/torelli_{koszul,comparison,incidence,reconstruction,lifting,separation,short_products,cubic_support,filtered,quintic,cubic_low,applications}.tex`。他稿に依存しない。`ct:thm:comparison` の内部次数、`ct:prop:incidence` の交わりのスキーム構造、`ct:lem:pic` の捩れの除去、三次の別証明 `ct:lem:segre` の判別式と階数一、`ct:thm:algebra` の同型類、`ct:lem:deformations` の標識、`ct:lem:rank` の階数差と大きい部分空間の積、`ct:lem:flag` の頂次数への積、`ct:prop:separated` の付値、`ct:thm:etale` のアフィン商と表示数、`ct:cor:open` の開埋込み、§7 の `ct:lem:small-socle` の二元体での階数・標数零での開性、`ct:prop:third` の文字の交換、`ct:lem:pencil` の節点、二つの滑らかな射影、§8 の `ct:lem:euler-homology` の外積の商、`ct:lem:blocks` の添字集合と法七の階数・制限の貼合せ、`ct:prop:cubic-test` の捩れを除いた格子、§9 の `ct:lem:filtered` の指数の上限、`ct:lem:fil-ranks` の微分と増分、`ct:lem:exchange` の一次式と Koszul 余鎖、§10 の `ct:lem:five-first` の十一変数での補足、`ct:lem:five-evaluation` の高さ一、`ct:lem:five-socle` の七次、`ct:lem:symmetrizer` の多項式への復帰、§11 の `ct:prop:cubic-low` の交換順序、`ct:lem:cubic-global` の指標と乗法の向き、`ct:lem:cubic-local` の二元集合での制限と三元集合での次数付き、`ct:thm:torelli` の三条件を確認する。境界への適用 `ctb:thm:unmarked` は主稿 `torelli_boundary.tex`。`notes/cubic-torelli.md` を参照。範囲外の十二～十四変数については `notes/torelli-bilinear.md` の二方向の積、純冪への二つの別々の特殊化、階数二の関係の開条件を確認する。次元の下界と持上げの存在を区別する。
- 周期稿の正本は `papers/veronese-periods.tex` と `papers/sections/periods_*.tex`。`notes/periods.md` を参照。平滑化稿と周期稿はともに他稿の aux なしで直接組版できるように保つ。二乗底変更前後の局所系、標識付き周期写像と粗空間、持上げ変更と固定した弧の同一視を区別する。周期像の復元は定理7.2・8.1・9.1で、全点の接空間、一般点の主偏極、非常に一般の点の同種関係を区別する。

- 三乗根交換稿は `papers/diagonal-cubics.tex` と `papers/sections/diagonal_*.tex`。他稿の aux に依存させない。`notes/diagonal-cubics.md` を参照。無標識での行和の規格化、周期付きでの変数の追加、一般の対角係数を持つ五変数の結果を区別する。五～七変数の一般の係数については主稿 `all_diagonal_low.tex` の `adl:lem:orders`、`adl:lem:levels`、`adl:prop:finite`、`adl:thm:fivefold`、`adl:prop:fourfold` の順で追う。三乗根交換稿から主稿への参照を作らない。任意変数数での一般の対角型は `all_diagonal_rotation.tex` の `adr:thm:marked`・`adr:thm:unmarked`。補題 `adr:lem:sectors` の動く座標数と指標、`adr:lem:minors` の残りの群の作用、符号三角形の消去を優先する。九変数は `all_diagonal_nine.tex` の `adn:thm:sevenfold`。三乗根交換稿主定理 C では最上次数の二つ下を使い直下の消滅は仮定しない。九変数の `adn:prop:finite` で九位数の反復軌道と符号の混在、指数四への射影、五つの非零符号重みの除外を確認する。奇数位数は主稿 `all_diagonal_odd.tex` の `ado:thm:odd`。重みの閉路和、`ado:lem:extra` の三巡回の外の一点、`ado:lem:deficit` の無効な三元集合の下界と重複度を点検する。符号三角形と奇数成分の混在は `all_diagonal_triangles.tex`。`adt:lem:equivariant` で群の文字の次数、`adt:lem:long` で二値指標の負号数、`adt:thm:mixed` で積の中心性と出現を分けて調べる。`all_diagonal_mixed.tex` の `adm:thm:mixed` は中心性の仮定を外す。`adm:lem:phase` の閉路、対に非零の位相がある場合の二つの有限表、`adm:lem:gram` の内積表示、左右の核ごとの印、`adm:lem:half` の台の大きさ三と六、等号からの三列の和の復元を確認する。十二変数以上の三の倍数では他の二準素部分を含む混合型が残る。四次元の反例は §8 の符号と指標作用、§9 の楕円曲線の商・数値格子の根・偏極の族に分けて監査する。

- 符号型での変形連結性は主稿 `sign_euler.tex`。`sge:prop:euler` の一般の交換係数の公式、`sge:lem:ratio` の符号の偶奇、`sge:lem:packing` の上界、`sge:lem:eleven` の全列挙、`sge:lem:radical` と階数八の場合の順に確認する。有限表の件数は同型類の個数ではない。双対群の各対合を伴う問題には `sign_character.tex` を読む。`sgc:lem:parity` の奇数重み、`sgc:lem:bound` の下界、`sgc:lem:graph` の全域木と法九の重複度、`sgc:thm:geometric` の余分な二直線、`sgc:cor:family` の関手の比較を確認する。各対合を持ち上げる条件と無標識の任意の変形を区別する。`sge:thm:binary` の実現性の部分で残る六変数は `double_plane_cubic.tex`。`dpl:prop:locus` で原始格子全体における長根の可除性、`dpl:lem:degree` の平方零の類、`dpl:lem:lattice`・`dpl:lem:grid` の二つの整数計算、`dpl:lem:height` の三重接線の重複を点検する。`dpl:cor:binary` の積が消える点の実現は回転を保たない。

- 符号型の無標識実現は主稿 `sign_twenty_one.tex` の `st:thm:all` で全変数数を判定する。二十一変数での滑らかさと独立集合、二つの実装による交代形式の検算を確認する。単なる変形連結性への逆向きの推論に注意する。

- 主稿の `cubic_veronese_recovery.tex` は次数の倍数だけを残した完全交叉の問題。`cvr:thm:rigid` の総次数と Koszul 余鎖、`cvr:thm:split` の導分の固有値と小さい側が一変数の場合、`cvr:thm:action` の混合変形と全 Artin 次数を点検する。`notes/veronese-recovery.md` に文献との比較を置く。分離和での対象の一意性は Lin–Zhang Remark 1.5 で Wu に帰されている。圏自己同値の変形への作用と自己同値自体を区別する。

- 複数の対称行列式は主稿の `multiple_veronese_smoothing.tex`、`notes/multiple-veronese.md`。`mvs:thm:family` で六剰余からの相対対角の帰納、`mvs:thm:intrinsic` で HH² の積による復元を区別する。`multiple_veronese_marking.tex` の `mvm:thm:recover`・`mvm:thm:action` では回転の保存を、`mvm:thm:bound` では回転を忘れた後の作用の有限性を調べる。同値の形式変形から一般点の部分環を比較する段階と、有限個の切片で代表を区別する段階を分けて読む。第一論文から主稿への依存を作らない。

- 各公表候補で P0 の証明監査を最優先し、独立に閉じた部分の推敲（P3）を内在的特徴付け（P1）・実現領域と降下（P2）と並行する。平滑化と対角三様体の判定を進め、並行して超曲面 Torelli 稿を監査する。`00_research_plan.md` と `notes/publication-plan.md` を参照。第一論文は独立原稿として管理する。著者・外部公開・投稿の合意を推測しない。
- [research-hub-okawa](https://github.com/uedakazushi/research-hub-okawa) の nc-cubic 項目、`00_research_plan.md`、本書、`notes/research_notes.md` を読む。中心課題は可換実現可能なクラスの内在的特徴付け。旧全称予想は三次元以上の各次元の反例により否定された。
- 相対対角の完全性、三次元のねじれ HH と五次元の Serre 自然変換環の圏論的同定を独立に監査する。因子別 PBW、Clifford 比較は各定理の仮定を維持する。周囲正則域、残余 smooth locus、実比較核、有限検算を区別する。
- 原稿の主張、独立読解、厳密計算、形式証明、新規性、組版を区別する。仮定・証明の所在・未完部分を明記し、一次資料を確認する。

## 構成・再現

- 正本は main。本文を持つ主原稿は `papers/nc-cubic.tex`、独立稿は `papers/veronese-smoothing.tex`（第一論文）、`papers/veronese-periods.tex`（周期稿）、`papers/diagonal-cubics.tex`（三乗根交換稿）、`papers/cubic-torelli.tex`（超曲面 Torelli 稿）、`papers/cubic-moduli-descent.tex` と `papers/mixed-sklyanin-cubics.tex`。日本語 LuaLaTeX・著者欄空欄。役割を保ち、証明を重複しない。
- 方針は目標・優先順位、README は入口・再生成、`notes/research_notes.md` は主題別ノートの入口、`notes/validation.md` は実施した検証範囲、`computations/README.md` は実行手順。詳細な数学は論文と主題別ノートに保持する。旧稿、旧版 ZIP、会話、作業ログ、重複記述、バックアップ、中間生成物を現行一式に入れない。必要な証明・反例・計算入力・証明書は削らない。
- `python3 scripts/check_sources.py`、必要な検算、`python3 scripts/build_papers.py` を repo ルートで実行する。証明環境内では節見出しコマンドを使わず `\textbf{...}\enspace` 等の通常の文字組版を用いる（ソース検査で確認）。七稿の相互参照を検査し、既存 latexmk / VS Code 設定を維持し PDF・SyncTeX を `build/` に出す。新規原稿・組版環境は research-hub-okawa のテンプレート・設定を参照。改名・移動時は input・root 指定・文献・相互参照・README・方針・ビルド設定を整合させる。
- 参照切れ、必要な計算・組版を確認する。実施不能な確認は理由を記す。資料整理を数学的証明の再検証とは扱わない。

## 保存と hub 更新（許可済み）

- 研究の区切りで方針・ノート・論文・README・必要な再現資産を更新し、通常 commit で main に push する。承諾不要。長時間作業では15–30分を目安に保存し、並行変更を保持する。force push・GitHub Actions の追加／起動は行わない。PDF は原則 Git に含めない。
- main が正本なので定常 Library 二重保存・ZIP は不要。push 不成功時の緊急保存、別途指示の場合のみ、両者の合意した非公開の保存先に限り Library を使う。既存 Library ファイルは明示指示なしに削除しない。
- 対象 repo を保存・確認した後、research-hub-okawa 最新を読み、nc-cubic の主要到達点・確実性・核心障害・次の一手・依存・正本・実資料確認日を更新する。詳細な証明・todo を hub に複製しない。実質的変化なしの日付更新は不要。他研究・並行変更を保持し、通常 commit で hub main に反映する。
- repo 保存・hub 更新・生成・計算・組版・数学的検証を別々に確認・報告する。hub 更新が不成功でも成果は先に保存し、未反映事項と理由を報告する。
