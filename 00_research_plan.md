# 研究方針：非可換三次超曲面の可換実現と障害

2027-01-01 / v189。正本：本リポジトリ main。まず本書と [AGENTS.md](AGENTS.md) を読み、詳細は [主題別研究ノート](notes/research_notes.md) に進む。

[三次七様体の復元](notes/torelli-spectrum.md)では、乗法の階数の下界で等号が成り立つ場合を決定した。これで [Lin–Zhang の問1.6](https://arxiv.org/abs/2611.05915v1) の全範囲で非常に一般の点を原始有理 Hodge 構造から復元できる。[五次三様体と Calabi–Yau 超曲面](notes/torelli-calabi-yau.md)では、四次完全交叉に対する表示の復元と、核の同値の族に対する作用を扱う。長さを制限した原始整 Hodge 写像の復元には一方の Zariski 開条件で十分である。[次数と変数数を指定しない次数付き行列因子化の分類](notes/torelli-unmarked.md)を得た。対角交換型で $3\mid N,\ N\ge15$ の混合型も扱った。[変形空間の作用](notes/diagonal-effective.md)から、双対群の二準素部分の像が符号であり、可換側での非自明な一次の重みが二座標の反転であることを得た。[三辺の六端点](notes/diagonal-three-edges.md)と[二座標の重複度](notes/diagonal-pair.md)から、非自明な成分が二つ以上あるときに三角形を復元した。非自明な成分が一つの場合も[木と一般のグラフ](notes/diagonal-graph.md)で解決した。可換実現を仮定せず、変形連結性だけでどこまで行列を制限できるかを調べる。九変数の二次完全交叉で[スカラー以外の導分がある場合](papers/sections/torelli_nonscalar.tex)を解いた。射影自己同型群が有限のときも[二本の一次式を指定した判定](papers/sections/torelli_two_lines.tex)を得た。そうした二本の存在と、二次完全交叉の中での積の次元を調べる。

[二次完全交叉の積](papers/quadratic-products.tex)では、独立な同次数の斉次式を五本まで加えたときの次の次数の評価と等号を得た。これにより長さ六以下の二次式の正則列を含む任意の斉次イデアルに対して Eisenbud–Green–Harris 予想を示した。五本の等号の証明では、三次式が定める有理写像の基点でブローアップし、双対化層と例外因子を比較した。七変数の商での二次から三次への評価を得た。[七変数の中央の一段](notes/quadratic-products.md)では三次式を六本加える場合まで示した。残る五通りでは低階数の行列の変動と一次の縮約の変数の空間を調べる。一般の変数数での評価を九変数の復元に戻す。

[完全交叉の Fano 問題](papers/fano-monodromy.tex) では、三次七様体の三次元線型空間を含む全ての非例外型で、任意標数の全対称群と分岐因子の多重次数を示した。複素数体上で中間次元の一つ下の七型では、非常に一般の線型空間の差の Abel–Jacobi 像の独立性を得た。[三次七様体稿](papers/cubic-sevenfold.tex) で三次元線型空間の相対 Fano スキームを単純対象のモジュライの開部分として実現し、対称障害理論と局所長を求めた。球面捻りから数値格子の特殊線型群全体と、加法的不変量に自明に作用し安定性条件の連結成分に自由に作用する可算無限階数の自由群を得た。三次元線型空間の超平面切断の整係数での有理同値を得て、非常に一般の点で内部シフトを含めた球面対象の捻りによる代数的 K 群の作用を決定した。[外積稿](papers/cubic-cycles.tex) で線型空間の差の外積の関係を、三次七様体と五次三様体では全て決定した。三次七様体では完全関手の類の作る群も決定し、対象の K 群では消える中心を外積で検出した。[中間ホモトピー稿](papers/complete-intersection-monodromy.tex) で奇数次元完全交叉のモノドロミーと群拡大の分裂条件を求めた。七型で線型空間と線型切断を境界に取る相対ホモロジーの整モノドロミーを決め、Abel–Jacobi 像を同時に割る被覆を分類した。[線型空間指定稿](papers/marked-complete-intersections.tex) では、この飽和性と入射対応から、七型で各次数に独立な条件を課せる最大数までの指定に対し、関数体上の整 Chow 群と許容正規関数を求めた。[三様体の写像類群への像](notes/mapping-class.md) は全ての多重次数で決定した。中間ホモトピー群上で自明なモノドロミーを、円板に台を持つ元で割ると、位数が十二を割る巡回群となる。[超曲面 Torelli 稿](notes/torelli-weights.md)で十二変数の三次式と八変数の四次式に対し、部分環からの完全交叉の復元と指定した同型の持上げを得た。さらに五次以上の一様な下界を示し、エタール性の範囲全体でモジュライの開埋込みを得た。平滑化稿にある別の表示の置換群には二点での微分を取り直す必要がある。

**第一論文と並行し、超曲面 Torelli の証明を監査する。** [超曲面 Torelli 稿](papers/cubic-torelli.tex) の比較定理、入射対応の復元、指定した同型の持上げと開埋込みを点検し、適用範囲を広げる。独立稿 [veronese-smoothing.tex](papers/veronese-smoothing.tex) を [係数とモジュライ](papers/sections/determinant_base.tex) → [対角](papers/sections/determinant_smoothing.tex) → [相対比較](papers/sections/determinant_window.tex) → [重み付き対角](papers/sections/determinant_sectors.tex) → [三重積](papers/sections/determinant_transversality.tex) → [同時平滑化](papers/sections/determinant_moduli.tex) の順に読む。この原稿は `latexmk papers/veronese-smoothing.tex` で直接組版する。[同値の持上げ](papers/sections/determinant_lifting.tex)と[形式変形と接触次数](papers/sections/determinant_deformations.tex)に続き、[標識の変更](papers/sections/determinant_unmarked.tex)と[平滑化の補間](papers/sections/determinant_variation.tex)、[零切断全体での形式分類](papers/sections/determinant_relative.tex)、[エタール近傍での実現](papers/sections/determinant_algebraic.tex)まで同じ原稿で読める。[穿孔側の一般次数](papers/sections/determinant_degree.tex)と[三次式の束](papers/sections/determinant_pencil.tex)は §4 と命題7.1 の判別式の計算から読める。§14 の[軌道上の臨界点](papers/sections/determinant_critical.tex)で一般次数の下界を改良し、§15 で[三次四様体の表示の一般次数](papers/sections/determinant_fourfold_degree.tex)を求めた。§16 では[七変数での完全旗](papers/sections/determinant_fivefold_degree.tex)から二つの非消滅条件を一緒に扱う局所方程式を得て、§17 で[三次五様体の表示の一般次数](papers/sections/determinant_fivefold_localization.tex)を決定した。[証明監査](notes/fivefold-audit.md)を参照。

同じ行列式族の [周期稿](papers/veronese-periods.tex) は [整サイクル](papers/sections/periods_cycles.tex) → [規格化した留数](papers/sections/periods_residues.tex) → [平坦極限と法微分](papers/sections/periods_differential.tex) → [主偏極の族](papers/sections/periods_moduli.tex) → [持上げの比較](papers/sections/periods_lifts.tex) → [接空間の一次延長](papers/sections/periods_prolongation.tex) → [三様体の復元](papers/sections/periods_torelli.tex) → [同種写像](papers/sections/periods_isogenies.tex) の順に独立に読める。次は [検証の要点](notes/periods.md) に沿って一般 Torelli と像の境界を照合し、特殊点での両像の重なりを調べる。

[研究と公表の計画案](notes/publication-plan.md)に、候補ごとの中心定理・判定条件・周辺研究との分担・着手順を置く。現行十四稿の本文と証明の所在を保つ。第一論文は独立した原稿として管理し、公表・著者・投稿は両者で決める。

## 1. 研究目標・達成基準（研究固有）

旧全称予想は広い定式化でも、滑らかな proper な圏族による可換三次との変形連結性を課す定式化でも否定された。これを再び一般予想として掲げない。

- どの非可換三次超曲面の Ku が同次元の滑らかな可換三次超曲面の Ku と同値かを、圏の内在的なデータから判定する。
- 実現可能領域・非実現領域・境界を具体的な moduli で決定する。比較先と実核を構成し、必要な標識・中心作用・周期を追跡する。
- 指定クラスでの十分条件と実現構成を目指す。一般の必要十分条件が未完成である間は、適用範囲を明記する。

## 2. 現在の到達点と確実性

| 項目 | 現行原稿に記載した結果・限界 |
|---|---|
| 次数一三様体からの平滑化 | 定理 `dsm:thm:global`、系 `dsm:cor:product`。全滑らかな次数一三様体のモジュライスタックで λ＝標準形から降下した O(1) の切断束の双対の行列式。λ の零切断の開近傍で相対 smooth proper な同時平滑化。穿孔側から三次五様体のスタックへ表現可能エタール。Serre 三重積の余核は零切断上の λ⁴、普遍特殊圏を保つ直積は不可能。 |
| 接触次数 | 通読稿の補題5.1・命題5.2で小拡大の比較を証明。定理6.1の35変数は標識付き通常 Artin 同型類を与える。滑らかな連結因子の法線束の m 乗は λ の引戻し（命題7.2）。全モジュライでの必要十分条件は Nᵐ ≃ λ、Pic は λ で生成され位数300（命題7.1・定理7.3）。[別証明](notes/contact-cubic.md)では原始三次式の行列式軌道への接触は 2m。 |
| 標識を忘れた変形と非一意性 | 第一論文 §§8–9。自己同値が変形に誘導する作用の像は三様体の自己同型群。持上げだけの変更は一般点で33方向、係数を動かせば同じ $(N,m)$ で任意の $L\ge1$ について $34L$ 方向を区別する。比較はモジュライへの射影を固定。 |
| 形式分類と代数性 | 第一論文 §§10–11。各 $(N,m)$ で射影を固定すれば $T_{\mathfrak M}\otimes N^{-2j}$ の切断の列の $\mu_m$ 商、零切断上恒等な全ての形式自己同型を許せば一点。前者で開近傍上の実現、エタール近傍上の実現、全形式同型類は順に真の包含となる。中央の判定は級数の代数性で、必要な近傍の次数は非有界。 |
| 穿孔側の表示の個数 | 第一論文 §§12–17。完全偏極による一般の三次五様体の表示はちょうど245,162,889個あり、互いに同値でない同数の特殊圏を得る。六変数の表示は一般にちょうど24,555個、Fermat 式上の枠は972点。各束の原点以外の特異値は七変数234個、六変数117個で、係数空間上での置換は全対称群。[交点数と置換](notes/polar-pencil.md)。 |
| 中間 Jacobian の極限 | [周期稿](papers/veronese-periods.tex) 主定理 A・B、定理4.4・6.1。二乗底変更後に $H^5_{\rm lim}\simeq H^3(Z_H)(-1)$ を整偏極込みで得る。局所周期写像は方程式の $u$ 座標で階数35、三様体の像の閉包は三次五様体の像の閉包で因子。全パラメータでの局所比較と、法方向だけを動かした弧の非一意性を区別する。[照合と限界](notes/periods.md)。 |
| 一般 Torelli と像の境界 | 周期稿 主定理 C、定理7.2・8.1・9.1。全ての滑らかな次数一三様体を周期の接空間から、一般のものを主偏極中間 Jacobian から復元する。実際の両像の交わりの閉包は次元33以下。非常に一般の点で中間 Jacobian の自己準同型は整数倍で、滑らかな三次五様体のものとは同種でない。 |
| 無標識の対角交換型 | [主稿定理30.86・系30.90](papers/sections/all_diagonal_graph.tex)。$N\ge5,\ N\ne6$、非零中心三次式かつ全 coherent 圏が proper なら、無標識の可換実現と、許された三捩れの変更後に回転を保つ可換実現の存在は同値。分解を与える行列は番号を固定すれば一意。[証明の分岐](notes/diagonal-graph.md)・[判定器](computations/verify_diagonal_rotation.py)。 |
| 混合型の二準素部分 | [主稿 §30.25](papers/sections/all_diagonal_effective.tex)。$N=3k\ge15$ で可換実現があれば、二準素部分の双対の変形への作用は符号となる。可換側の一次式に現れる非零の重みは、もとの座標の二つだけを反転する。作用の忠実性を仮定しない。 |
| 三と互いに素な位数 | [主稿 §30.24](papers/sections/all_diagonal_coprime.tex)。全 $N\ge5$ で双対群の交代跡に非自明な並進対称性がない。六変数を除き無標識実現には符号型を要し、孤立点と三角形の直和および三つの変数の積の出現で判定できる。二準素部分の指数が四以上なら、三捩れも許して最高位の対合の群と二次の重みを比較する。 |
| 十二変数の一般の対角係数 | [主稿 §30.23](papers/sections/all_diagonal_twelve.tex)で $(\dim HH_4,\dim HH_2)=(1,220)$ を変形連結性と同値にした。積に双対な階数二以下の形式が張る空間の次元 $0,20,39$ で可換実現とその境界を分ける。五頂点の完全グラフでは $\dim HH_2=340$。[候補の生成](computations/verify_diagonal_twelve.py)・[有限和](computations/verify_diagonal_twelve.cpp)。 |
| 符号三角形と奇数位数の混在 | [主稿 §30.21](papers/sections/all_diagonal_triangles.tex)の群作用を保つ比較と[§30.22](papers/sections/all_diagonal_mixed.tex)の六座標の留数の内積表示。各三角形で奇数成分の三列の和が定数列であることを数値的等号から導く。変形連結性を行列で、実現を三変数の積の出現で判定。二成分が非零の六変数は $\dim HH_2=1$ で判定。[検算](computations/verify_diagonal_triangles.py)と[内積・例外項](computations/verify_diagonal_mixed.py)。 |
| 奇数位数の対角交換型 | [主稿 §30.20](papers/sections/all_diagonal_odd.tex)。交換係数の位数が全て奇数なら $N\ne6$ で変形連結性と無標識の可換実現を同じ高々二つの Hochschild 数で判定。三捩れ以外の例外項を含めても、等号には三乗根が必要。[検算](computations/verify_diagonal_odd.py)。 |
| 三乗根交換型の全変数数 | [独立稿](papers/diagonal-cubics.tex) 主定理 A・B。$N=3k+2$ と $3k+1$ でそれぞれ $HH_k$ と $HH_{k-1}$ が上界に達することと可換実現は同値。規格化後の Cayley 変換から比較核を構成する。回転と三乗周期を指定すると、規格化前の行列で全 $N\ge5$ を判定できる。[監査](notes/diagonal-cubics.md)。 |
| 三の倍数と四次元の反例 | [同稿 §§7–9](papers/diagonal-cubics.tex) 主定理 C・D。$N=3k\ge9$ では $HH_k,HH_{k-2}$ が判定する。六変数で負符号の Fermat 点は判別式3の K3 曲面の導来圏で、可換三次四様体の Ku と変形連結だが非実現。数値格子の全ての $A_2$ の直交補に根がある。[反例](papers/sections/diagonal_k3.tex)。 |
| 複数の対称行列式 | [主稿 §30](papers/sections/multiple_veronese_smoothing.tex)で三次の変数数 $N=6r+b\ge7$ に対し $r$ 方向の平滑化、三重積の余核 $\bigoplus_a\mathcal O/(t_a)$、標識付き形式変形、可換実現の補集合の単純正規交叉を証明。$HH^2$ の積から交わる成分数が分かる。全 $n\ge5$ に変形連結な反例。[監査](notes/multiple-veronese.md)。 |
| 特殊圏の式と標識の変更 | [主稿 §30.6–8](papers/sections/multiple_veronese_marking.tex)。回転を保てば次数四までの積で元の重み付き式が決まる。標識変更の作用の像は安定化群の $\mu_3$ 商。回転を忘れても式の同型類の個数と誘導される作用の位数の積に $N$ のみの上界がある。境界の成分を保つ座標で線型化できる。 |
| 一般の対角型の可換実現 | [主稿 §29](papers/sections/all_diagonal_rotation.tex)、回転付きは全 $N\ge5$、無標識は $3\nmid N$ で判定。Serre 三乗・二次関係による条件と、三乗根巡回と符号三角形のブロックおよび支持条件。可換実現なら全係数が六乗根。[判定器](computations/verify_diagonal_rotation.py)。 |
| 超越格子と実現数 | [三次四様体の実現数稿](papers/cubic-partners.tex) 主定理 A–U。超越階数 $2\le r\le20$、判別式 $d$ が十分大きければ、実現性は局所条件で決まり、存在するとき実現数は $d^{(21-r)/2+o(1)}$。階数十までは局所障害なし。階数十一に無限系列。自己同型の補正項と巡回三重被覆の実現数 $d^{(22-r)/4+o(1)}$ の局所条件。超越階数二十で三乗根が作用する場合を分類し、捩れ K3 曲面の位数と各位数の表示数を決定。全階数で表示数と曲面数の最適な増大指数を求めた。Hassett 因子ではモノドロミー、捩れ K3 曲面への被覆の次数、有理的な選択の条件を決定。有限個の開集合に同じ圏を同時に実現し、Picard 数二十の一つの曲面に任意個の偏極を与える。超越階数二では最小平方の発散と等分布の同値、有界な場合の極限測度を決定。階数三以上で同じ周期を持つ表示の確率収束を判定し、分岐の周期で四様体全体に等分布する条件と同時実現の各素数で独立な有限条件を得た。共通の超越格子を常に取れるのは、曲面上の Brauer 類の位数を指定すると階数十八まで、指定しなければ十九まで。分岐三様体を含めるとそれぞれ偶数階数十六と十八まで。有理的な三乗根の作用を五つの単因子で分類し、超越階数二十で等分布しない場合の極限と開集合に達する条件を決定した。超越階数二十二で巡回被覆への有理 Hodge 等長写像の最小指数と有理的な選択を決定し、一つの一般の巡回被覆からの等分布を得た。両方向のモノドロミーと、巡回被覆上での Galois 閉包の包含関係を決定した。 |
| 六変数の負符号型 | [同稿 §§12–14](papers/sections/diagonal_family.tex) 主定理 E。四係数の族で実現領域もその補集合も解析的に稠密で、非常に一般には非実現。三乗根型の変形連結性は $HH_2,HH_1$ で判定でき、[主稿の帰着](papers/sections/all_diagonal_low.tex)から全ての対角係数にも同じ判定が従う。 |
| 判別式243の超越格子 | [三乗根交換稿 §§10–11](papers/sections/diagonal_discriminant.tex) で判別群 $(\mathbb Z/3)^3\oplus\mathbb Z/9$、符号 $(2,4)$ の超越格子から三次四様体での実現を判定。位数九の元から同型類の数が零か三に決まり、後者の全自己同型群と巡回三重被覆の表示の分布も決まる |
| 平面二重被覆と三次四様体 | [主稿 §30.13](papers/sections/double_plane_cubic.tex)。シンプレクティックな Klein 四元群が次数二の偏極を保つ平面二重被覆の導来圏を、判別式14の三次四様体で実現。六変数の符号型の変形連結性と無標識実現が同値。[格子の検算](computations/verify_double_plane_lattice.cpp)・[組合せの検算](computations/verify_double_plane_grid.cpp)。 |
| 符号型での無標識実現 | [主稿 §30.19](papers/sections/sign_twenty_one.tex)で全ての $N\ge5$ を判定。孤立点と三角形の直和で、六変数以外は各三角形の積の出現が必要十分。二十一変数の変形連結性には最高次の HH と Euler 数を使う。[二つの検算](notes/diagonal-cubics.md) |
| 符号による交換 | [主稿 §30.11–12](papers/sections/sign_euler.tex)で一般の交換行列から Euler 数を求める。符号なら十九変数まで、また二進階数六までの全変数数で、可換三次の Euler 数との一致が変形連結性を判定。積の有無で実現を判定する部分は六変数を除く。[整数による有限表](computations/verify_sign_euler.cpp)・[固定点公式の検算](computations/verify_diagonal_euler.py)。 |
| 線型空間の指定 | [主定理 A–C](papers/marked-complete-intersections.tex) で中間までの整 Chow 群と許容正規関数、三つの二次式での中間 Jacobian の有理点を決定した。 |
| 中間ホモトピー群 | [主定理 A・B](papers/complete-intersection-monodromy.tex) で奇数次元三以上の全ての多重次数を扱った。節点を使って二次形式の値と核を同時に求めた。主定理 C・D で七型の相対ホモロジーと割り算の被覆に適用した。主定理 E–G で三様体の写像類群への像とその有限剰余を求めた。 |
| 線型空間の外積 | [二次の無限小不変量](papers/cubic-cycles.tex) により、六型の非常に一般の点で関係を不変直線に絞った。対称部分では代数的同値でも同じ結論を得る。三次七様体の二乗で Griffiths 群の Abel–Jacobi 核に次元51,677,427,815の空間を得た。 |
| 三次七様体の圏 | [単純対象の相対モジュライ](papers/cubic-sevenfold.tex) への開埋込みと対称障害理論。全ての滑らかな点で重み付き Euler 数は321489。一般点ではこの個数の互いに直交する三次元球面対象を得る。接空間の次元は0,1,2,4、各層の一般の局所長は1,2,4,16で、三重切断では81。自己同値は非常に一般の点で全ての Hodge 等長変換を実現する。安定性条件の成分の集合には階数321489の自由アーベル群が自由に作用する。代数的 K 群で数値格子に見えない平行移動は階数642976。完全関手の類ではこの部分が二段冪零群になり、中心は階数51,677,427,815。 |
| 有限な Fano 問題 | [独立稿](papers/fano-monodromy.tex) で三次曲面の直線と二つの二次式の正次元の問題を除き全対称群を得る。三次七様体では321489個、分岐因子の次数は標数二以外で34169688、標数二で17084844。非常に一般の三次七様体では321488個の差が有理 Griffiths 群で独立である。 |
| 二次完全交叉の積 | [独立稿](papers/quadratic-products.tex)。主定理 A・B で $p=2,3$ 本の $e$ 次式の積の次元は $p(n-e)-\binom p2$ 以上で、等号を分類。$p=e=2$ は Chen の問。[主定理 C](papers/sections/products_examples.tex)で長さ六以下の二次式の正則列に対して全ての次数で Eisenbud–Green–Harris 予想。[主定理 D](papers/sections/products_four.tex)は四本の下界、[主定理 E](papers/sections/products_seven.tex)は七変数または商の二次の次元が十四以下のときの三次の評価。[主定理 F](papers/sections/products_middle.tex)は七変数で三次式を六本加える場合。[主定理 G](papers/sections/products_four_equality.tex)は四本の等号、[定理17.2](papers/sections/products_five.tex)は一次で消える組合せがない五本の上界。[主定理 H](papers/sections/products_quadrics.tex)は五本の下界。[主定理 I](papers/sections/products_quadratic_equality.tex)は二次式五本での等号。[主定理 J](papers/sections/products_blowup.tex)は任意次数の五本での等号。[有限検算](computations/verify_quadratic_products.py)。 |
| 超曲面 Torelli | [独立稿](papers/cubic-torelli.tex)で $d\ge3$、$N(d-2)>4d-2$ のとき $d$ 次 Veronese 部分環の同型を $d-1$ 次完全交叉の同型へ $\mu_d$ を除いて一意に持ち上げ、モジュライの開部分を得る。[定理6.18](papers/sections/torelli_higher_weights.tex)で任意の次数を扱う。$d\mid N$ で無限小変動と非常に一般の点での有理 Torelli を得て、$N=d\ge6$ の Calabi–Yau 超曲面を含む。[定理6.23](papers/sections/torelli_spectrum.tex)・[6.24](papers/sections/torelli_five_variables.tex)で三次七様体と五次三様体も扱う。これら二例の無限小変動には一方に開条件がある。九変数では[定理12.6](papers/sections/torelli_nonscalar.tex)により次数零の導分が二次元以上あれば開条件を外せる。[定理12.17](papers/sections/torelli_two_lines.tex)では二本の一次式の関係から指定した同型の持上げを得る。$3\le d\le N,\ N\ge5$ で三次四様体を除き、全点で回転を指定しない圏論的 Torelli を得る。三次では $N=3k\ge9$ も全て対象。[§6 後半](notes/torelli-weights.md)では三次の十二変数以上と四次の八変数以上を一様に扱う。[主稿 §30.18](papers/sections/torelli_boundary.tex)で同値の作用、複数の行列式の境界の一意性、符号型の可換実現を回転なしで判定。 |
| 剰余次数と無限小変動 | [超曲面 Torelli 稿 §12](papers/sections/torelli_residues.tex)で $d\nmid 2N$、$N(d-2)\ge2d$ なら全ての指定同型を持ち上げる。一般の Artin Gorenstein 環に対する二つの双対と、偶数次での小行列式の復元を使う。$N\ge4$、$d\nmid N$ で三次曲面を除き、無限小 Hodge 変動の一つまたは二つの乗法から、完全対の指定なしに全ての点で Jacobian 環と接空間の同型を復元する。既知の一般有理・圏論的 Torelli との比較は[ノート](notes/cubic-torelli.md)。 |
| 次数と変数数を指定しない同値 | [超曲面 Torelli 稿 定理19.1](papers/sections/torelli_unmarked.tex)。内部シフトなしで次数付き行列因子化の同値を、$N\ge2,\ d\ge3$ の滑らかな全ての点で判定する。四次 K3 曲面と三次四様体の組の中では整 Mukai 格子の Hodge 等長同型、その他では次数と変数数の一致と射影同型が必要十分。 |
| 回転と整格子 | [超曲面 Torelli 稿 §§16–18](papers/sections/torelli_lattice.tex)。$N\ge2,d\ge3$ で次数付き行列因子化の位相的 $K$ 群の格子、回転を保つ同値の作用を決定。$h=\gcd(N,d)=1$ なら全ての同値を含む。$N\ge4$、三次曲面を除いた非常に一般の点で、Hodge 等長群が有限となるのは $h=1$ または $N/h$ 偶数のときに限る。$h>1$ で回転を指定しない自己同値の像が残る。 |
| 同値核と原始整格子 | [超曲面 Torelli 稿 §14](papers/sections/torelli_equivalence.tex) と [§15](papers/sections/torelli_primitive.tex)。$3\le d\le N,\ N\ge5$、三次四様体を除き、同値は偏極付き原始整 Hodge 同型を与える。稠密開集合上で圏論的 Torelli が成立すれば、同値核の層から射影同型の層へのエタール射を得る。原始部分ではこの射影同型と符号だけ異なる。§16 で超平面類から来る部分との整数係数での貼合せを計算。 |
| Veronese 部分環と回転を忘れた同値 | [主稿 §§30.15–17](papers/sections/cubic_veronese_recovery.tex)で $N(d-2)\ge2d+1$ の完全交叉の多項式構造の剛性と一様有限性。三次、$N\ge9$ で分離和の表示は一意。$N=3k\ge9$ の分離和では全ての同値の標識付き変形への作用を復元する。 |
| 符号型の対合を保つ問題 | [主稿 §30.14](papers/sections/sign_character.tex)で、双対群の交代跡が射影線型作用で得られる条件と各対合を伴う変形連結性を全 $N\ge5$ で判定。$N=3k\ge9$ で双対群の $HH^2$ への作用が座標変換から来る可換実現は、回転を保つ実現と同値。[検算](computations/verify_sign_character.py)。 |
| 任意の対角係数の七様体 | [主稿 §30.9–10](papers/sections/all_diagonal_nine.tex)。九変数で $(\dim HH_3,\dim HH_1)=(1,84)$ と変形連結性が同値。その中で $HH^2$ 同士の積の双対に階数二の非零形式があるときに限り可換三次で非実現。三変数の平方を用いる35次元の族。[検算](computations/verify_diagonal_nine.py)。 |
| 任意の対角係数の低次元 | [主稿](papers/sections/all_diagonal_low.tex)で重みの二軌道から五変数の六乗根制約を再証明。七変数では $\dim HH_1=21$ と変形連結性が同値。その中で三重積の階数35が三次五様体での実現を判定し、残りは次元13の次数一三様体の像。六変数では $\dim HH_2=1$ の下で三乗根型か偶符号型に帰着。[検算](computations/verify_diagonal_low.py)。 |
| 三次元量子 Fermat 型 | `qfo:thm:obstruction`、`qfo:cor:central-family`。残余圏の HH₁, HH₀ の次元は (1,10)、滑らかな可換三次三様体では (5,2)。固定環の射影生成と例外対を確認。全滑らかな中心三次商で、通常の固定点公式を二つの群に適用しても同じ残余次元を得る。 |
| 五次元反例 | `nfc:thm:counterexample`。変形連結な smooth proper 族で可換実現点と非実現点が共存する。Serre 関手に由来する自然変換環の積を利用。 |
| 内在的必要条件・非閉性 | `nft:prop:triple`、`nft:prop:jacobian-necessary`、`nft:cor:nonclosed-cubic-locus`。七変数の三次式族で滑らかなパラメータ領域から原点を除いた実現 locus。三重積の階数が可換実現点35、原点34。必要条件を一般の十分条件とはしない。 |
| 指定 Sklyanin 表示 | 任意の固定 smooth 標準 Sklyanin 因子の組に対する、指定境界を保つ因子別 PBW・中心持上げの比較。固定 tensor 境界では `ifp:thm:factorization`、`ifp:cor:central-comparison`。全 intrinsic 表示の分類ではない。 |
| 複数中心変数 | `mcb:thm:smooth-locus` の偏極三次による smooth locus の判定と、逐次構成した三次への実 Ku 比較。X_pol と Y_it の一致・実核の貼合せは別問題。 |
| Clifford 混合表示 | 一方向九変数、双方向十八変数および二十変数の形式比較。周囲 AS/CY 正則域と残余圏 smooth 域を区別する。比較の稠密開・有限 étale 降下と全係数領域の比較を混同しない。固定 Hesse 切片の十二係数の決定・大域核は未完了。 |
| モジュライと標識 | 全 O 標識、相対積、中心作用、Picard 補正・Kummer 降下等の結果は各表示・標識条件の下で成立。全標識付き核 gerbe の中立化を一般に結論しない。 |

この表は原稿の主張の整理であり、この版での全証明再検証を意味しない。正確な仮定・証明所在は各論文・ノート、独立監査と計算の範囲は [検証範囲](notes/validation.md) を参照する。

## 3. 優先順位と着手方法

各公表候補について P0 の証明監査を最優先する。独立に閉じた部分は P3 の原稿整備に進め、P1・P2 の全解決を待たない。全体の問いは、可換実現性が変形でどこまで保たれ、その境界を何が検出するかである。誤りがあれば依存する主張も訂正する。

1. 第一論文は全モジュライ上の同時平滑化と接触次数の分類を中心に置く。単独稿 §§1–7 の証明を独立に点検し、相対 Orlov 比較・重み付き対角・作用亜群上の降下を詳述した。調べた公開資料では同じ構成・分類を確認していない。次は両著者の通読で補題2.7・3.1、定理4.1、命題5.2・7.2を重点に照合し、未索引の関連研究の有無と公表範囲を確認する。一般の滑らかな因子での必要条件と、線束上での存在判定を区別する。§§8–9 では作用の逆極限、二次係数の比較、射影を固定する条件を点検する。§§10–11 では同値の降下と形式級数の代数性に使う準有限性を点検する。§§12–13 では六つの Fermat 表示を用いた下界と法座標の分離を確認する。§14 の Euler 数の積分と四乗底変更を点検する。§15 の旗と二次曲線の積分を再点検する。七変数では §§16–17 の局所公式、重み付き直線の補正と[低次の別計算](notes/polar-flag.md)を照合する。表示の個数が確定したので、表示に作用する置換群と、係数を固定した束の特異値に作用する置換群との違いを調べる。[階数による計算](notes/polar-ranks.md)と[超平面切断による計算](notes/polar-fivefold.md)は別の分解として用いる。形式分類については開近傍での実現条件を調べる。中間 Jacobian の極限と法微分は別の独立稿で証明した。その入力に圏族の存在を使わない。
2. [三乗根交換稿](papers/diagonal-cubics.tex)を独立に監査し、五変数と七変数の HH₁ 判定を、主稿 §29 の二次関係による一般の判定と照合する。九・十二変数の全係数での無標識判定、奇数位数の一様評価、符号三角形での同変比較と内積表示を点検する。十五変数以上の三の倍数では、[無標識の判定](notes/diagonal-graph.md)で用いた変形への作用と重複度の復元を点検し、可換実現を仮定せず変形連結性からも行列条件を得られるか調べる。符号では Euler 数の等号条件を高階数に広げ、他の位数を含む場合は部分群の公式を使う。複数の行列式の相対対角と特殊圏の復元を監査し、$3\mid N$ での回転を忘れた一意性と極限の幾何を調べる。六変数の偶符号の次数14の格子を監査し、[三乗根の負符号の型 (4,2)](notes/diagonal-family.md) では二段の同変化の整周期と安定性条件の成分を確認する。[実現数稿](notes/cubic-partners.md)で三進での固定部分と二次形式の可除性を監査する。超越階数二十一のモノドロミーの三点集合と被覆の次数を監査し、同時実現での原始性と分岐への制限を確認する。超越階数二の円法と極限測度の計算を監査する。最小指数の格子の一意性、算術群の指数と置換群の核の三進・十一進の例外を監査し、判別式が有界な場合の実現領域を調べる。小さい判別式では根の重複を調べる。併せて rotation と二十変数 Clifford 族による三次四様体の幾何的変形の認識とする。
3. 固定境界 Sklyanin 族の全 smooth 係数での実比較、中心同変核の最小定義次数を順に精査する。抽象圏からの軌道生成対象の回収を長期課題とする。

### P0：次数一境界と既存の反例の検証

**重点**　相対対角は特殊側の六剰余の生成、ねじれ格子、ホモトピー直和因子、穿孔側の三剰余への分解に分けて証明した。再検証の焦点は、グローバルな Serre 関手の線束因子、通常 Artin 変形と形式 hull の単射、全ての高次ジェットでの余核の自然性である。独立読解・計算・未確認範囲は [監査ノート](notes/fivefold-audit.md) に分ける。

1. 五次元：`nfc:thm:counterexample`、`nft:prop:triple`、`nft:prop:jacobian-necessary`、`nft:cor:nonclosed-cubic-locus`。Serre 自己同値の内在性、twisted MF 対角核の sector、自然変換環と乗法、生成性、相対 smooth proper 性を原典と照合する。通常 HH の一定性と三重積の非一定性を区別する。
2. 四次元は [三乗根交換稿](papers/diagonal-cubics.tex) の命題8.2・9.1、補題9.2・9.4、命題9.5を順に追う。三次四様体の周期像で排除する根の符号と、K3 族の偏極の次数を分けて監査する。
3. 三次元：`qfo:thm:obstruction` の射影生成・twisted sector・例外対と対角三様体の肯定比較（`ndc:cor:five-diagonal`）を別々に点検する。Baranovsky–Petrov のねじれ HH は定理6。Lin–Zhang の Serre 代数と Perry の HH 底変更の適用条件を確認する。

五次元の Koszul 偶奇・全次数の次元・Serre 公式の仮定の照合は [検証範囲](notes/validation.md) に記録した。非零係数での厚生成と相対残余射影の底変更も主稿で確認した。三次元の射影生成では右加群の準逆と有限次元部分の対応を確認した。全対角三様体では既存の分類と実比較から HH₁ 次元五が可換実現の必要十分条件になる。巡回型の合成障害は六平面で検出した。一対輸送の指標恒等式は固定レベルの原始留数積と二座標 Fourier 変換から導出し、分離和の周期同期も因子ごとの三乗・交換関係で確認した。三角形型では指定係数の可換標的、勾配 resultant と変曲点差の比較線束を確認した。P1 の偶符号五様体では全滑らかな被覆について二次関係の射影共通零点の空性を可換実現の必要十分条件とした。零係数で全二次関係が一つの勾配空間になる条件も、中心方向の二次形式の階数一と決定した。二楕円因子の五様体では二次関係から分離型の非順序 j 対を復元し、一中心の t=0 線型結合切片で最細分解を決定した。非零 uQ の純ブロック二次類に対しても、両元ブロックが結合する場合の分解と一側の場合の極による判定を得た。同一二因子の係数平面で分離型 locus は三点を除いた放物線となる。固定した異なる楕円因子でも、外積境界核は各ブロックの一次変形をその純二次類全体へ写す。三次元量子 Fermat のねじれ HH は、位数 27 の中心拡大と位数 9 の商群から独立に回収した。

三次元の型 II の肯定比較で、五変数三次判別式の引戻しを重複度まで求めた。五次元の次数一三様体への比較では、標的生成対象から剰余体を得る過程を切断多項式環上の次数付き Ext で再証明した。

### P1：可換実現可能性の内在的特徴付け

- [超曲面 Torelli の比較](notes/cubic-torelli.md)と[同型の持上げ](papers/sections/torelli_lifting.tex)から斉次完全交叉の多項式構造の一意性と開埋込みを得た。[三因子を使った交換](papers/sections/torelli_short_products.tex)、[純冪での一次の微分](papers/sections/torelli_cubic_support.tex)、[二段の消去と一次式の交換](papers/sections/torelli_filtered.tex)、[対称性からの一次式の復元](papers/sections/torelli_quintic.tex)、[三次の十五・十六変数での消去と対称性](papers/sections/torelli_cubic_low.tex)で三次から八次の範囲を広げた。[剰余次数の復元](papers/sections/torelli_residues.tex)により三次の十三・十四変数を扱える。[乗法の半安定な極限と重み](notes/torelli-weights.md)により十二変数でも復元と開埋込みを得た。これで $N\ge7$ の任意の二次完全交叉で残るのは九変数に絞られた。[四次の八変数以上](papers/sections/torelli_quartic_weights.tex)では単項式の倍元を数えて同じ復元を得た。[五次以上](papers/sections/torelli_higher_weights.tex)で残る数値条件を二項係数の比と46組の整数の表で示した。[積の階数の下界と等号](papers/sections/torelli_spectrum.tex)により、九変数では平方の系を含む開集合で任意の表示を復元した。[最小重みによる濾過](papers/sections/torelli_lowest.tex)と[八つの正の重み](papers/sections/torelli_star.tex)で、連続対称性を持つ全ての表示にも拡張した。[同型を除いて105次元の族](papers/sections/torelli_multiflag.tex)は二群のテンソル積にも滑らかな三次式の勾配にもならない。九変数の[双線型関係](notes/torelli-bilinear.md)から持上げを得るため、[二次の次元が七以下の商](papers/sections/torelli_small_quadrics.tex)とその[一次の Koszul ホモロジー](papers/sections/torelli_partial_symmetry.tex)を任意の変数数で調べた。一般点での対象の復元だけで全点での自己同値の作用を決定できる。対角交換型では十五変数以上で三角形以外の符号の配置が混在する場合と、四の倍数の位数を調べる。[分離和での復元と全点での剛性](notes/veronese-recovery.md)を出発点に、残る変数数で分離しない式に多項式構造が二つあり得るか、両方が勾配の変形と両立するかを調べる。
- Serre 自然変換環の積・生成次数・Jacobian 完全交叉性・勾配の積分可能性を精密化する。まず具体的 Sklyanin / Clifford 族で必要条件の十分性を検討し、反例があれば追加の内在的不変量を探す。
- 十分性は再構成と実比較核を伴う場合にのみ主張する。通常 HH の一致や smooth proper 変形連結性だけを十分条件としない。入口は [ku-realization.md](notes/ku-realization.md) と [優先検算](computations/README.md)。

二つの固定楕円因子を持つ一中心族では、既に滑らかな可換五様体との実比較を持つ圏について、二次関係から復元した三次式の二平面条件が族への所属の必要十分条件となる。五様体の方程式空間で余次元は固定した二つの曲線型で 23、型を動かすと 21。抽象圏で候補三次との実比較核を与える追加条件は定理 `cog:thm:recognition` に得られた。P0 では五次元原点の三つの Clifford 変換を指標 twist によって各非恒等 sector に対応させ、その積と平方を照合した。全滑らかな零係数被覆で自然変換環の最小生成次数は一（七元）と三（一元）であり、一次生成部分から漏れるのは次数三と四で各一次元である。一次生成部分を重み付き六次式の Jacobian 環の偶数部分から独立に計算し、全環の最小関係を確定した。三次元巡回型の比較核について、Liu の射影核の一意性と、Elagin の補題を適用する双加群圏を照合した。

偶符号族の非実現点では全環から重み付き六次式が復元される。六次式に平方項を加えて次数一 del Pezzo 三様体を構成し、その残余圏への実比較核を全滑らかな零係数点で得た。可換側の二次関係の積分も合わせ、偶符号族と全ての滑らかな可換三次五様体の Ku の合併で無標識圏同値は全環の次数付き同型と同値となる。Fermat 六次式の二つの符号表示も同値となる。次数一三様体の 34 次元モジュライでは像が 13 次元である。二変数の連結族では可換三次五様体としての実現領域と、その補集合の全同値類を決定した。次はこの重み付き比較の独立監査と、複数の表示が同じ抽象残余圏を与える場合の認識を進める。[証明](papers/sections/even_sign_sextic.tex)

可換三次五様体、すべての次数一 del Pezzo 三様体、偶符号五様体の残余圏の合併では三重積の核が完全不変量で、二重積だけでは同値類を決められない。既存の実核と合わせて固定二因子 Sklyanin 族の認識にも適用した。次数一三様体の形式 hull では被覆対合が持ち上がる変形を 34 次元の形式因子として認識した。全ての滑らかな次数一三様体でこの因子は三重積の退化因子にスキームとして一致し、法方向は可換三次への実際の平滑化で実現される。次は異なる座標・持上げでの族の同一視を調べる。まず二つの形式切片の比較を特殊ファイバーの同定とともに取り、穿孔側の方程式の座標変換と、被覆対合を含む核の貼合せに必要な整合条件を区別する。

**P0・P1 の到達範囲。** P0 の指定三項目は、下記の検証記録に原典・直接証明・計算の依存を対応させた。P1 の五次元では、積分可能な二次関係から得た候補三次が正しい比較先かを、周期付き厚生成対象とその自己三重 Massey 積で必要十分に判定できる。一般の $n\ge2$ でも外積型の軌道代数と滑らかな Massey 三次から標的と実比較双加群を構成した。指定 Sklyanin 比較域・偶符号 Clifford 族の肯定点は既存の核でこの条件を満たし、三重積階数 34 の点は満たさない。任意の抽象圏で自然変換環だけから生成対象を構成する問題は残る。[主稿の構成](papers/sections/cubic_orbit_generator.tex)・[P0 の照合表](notes/validation.md)

半安定モデルの二成分上には完全忠実核があり、固定した制限を保って残る二成分に貼ると階数零の対象に次数 0 と −1 が強制される。行列式の因子化の格子はこの貼合せを必要としないため、四成分への延長は平滑化の前提から外す。幾何学的実現を調べる際には指定した制限のどこを変えるかを明示する。[実核と必要な行列式](papers/sections/veronese_boundary_mutation.tex)

### P2：実現可能領域の幾何・実比較核・認識と降下

- Sklyanin / Clifford の肯定的結果を、全 O 標識の認識・表示の被覆に結び付ける。`ifd:thm:residual-a2` の中心チャートと unit/counit defect から残余 smooth locus の境界と核延長を調べる。
- Clifford：固定 Hesse 切片の十二係数を求める。選択した模型の一方向 Shamash の前三中間成分は構成・検算の記録がある（`ifj:prop:third-middle-certificate`）。残る成分と高次 homotopies、実比較核の special retract、四 probe の読出しを進める。計算設計・規格化は [clifford-deformations.md](notes/clifford-deformations.md) に集約する。
- 多中心：`mbl:cor:chart-kernel` の局所核を重なりへ制限し、自己同値・周期位相・Čech coherence を計算する。軸データから全比較を決めない。[mixed-sklyanin.md](notes/mixed-sklyanin.md)。
- 比較核の Kummer 三枝、因子 moduli 上の降下、標識付き核 gerbe・最小次数を調べる。尺度 torsor と核 gerbe を区別する。全 O 認識、相対双対・coherent 飽和、点関手の表示独立性も必要な範囲で検討する。[moduli-descent.md](notes/moduli-descent.md)。
- Clifford 二十変数族の全 smooth 係数への比較と、実現 locus の境界を重点課題とする。

### P3：公表単位の再設計と推敲

- [計画案](notes/publication-plan.md)に従い、第一論文の通読稿は後続稿に証明を依存させない。五次元の偶符号比較は必要な長さで掲載先を決める。三次元の反例と肯定例は同じ分類証明に組み込む。
- point / Poisson スキームの一致・不一致は可換実現から得られる幾何学的情報の限界を示す補助例。成立範囲の検証は [ku-realization.md](notes/ku-realization.md) に置き、独立の最優先予想にしない。
- 精密算術・中心作用・Picard 障害・周期の課題は [moduli-descent.md](notes/moduli-descent.md) を参照し、実現可能性の特徴付けに必要なら優先度を上げる。
- 現行十四稿から、後続未公表稿に証明を依存しない単位で公表用原稿を整える。先行研究と一次資料・適用範囲・論理依存を確認し、反例と構成結果を適切に関連付ける。新規性の網羅的確認・外部査読・形式証明は未完了。

## 4. 正本・依存関係・再現

- 主原稿は [papers/nc-cubic.tex](papers/nc-cubic.tex)。独立稿 [veronese-smoothing.tex](papers/veronese-smoothing.tex) は圏族、[veronese-periods.tex](papers/veronese-periods.tex) は中間 Jacobian、[fano-monodromy.tex](papers/fano-monodromy.tex) は線型空間のモノドロミー、[cubic-sevenfold.tex](papers/cubic-sevenfold.tex) は三次七様体の圏、[cubic-cycles.tex](papers/cubic-cycles.tex) は線型空間の外積、[complete-intersection-monodromy.tex](papers/complete-intersection-monodromy.tex) は奇数次元の中間ホモトピー群、[marked-complete-intersections.tex](papers/marked-complete-intersections.tex) は指定した線型空間と正規関数、[cubic-torelli.tex](papers/cubic-torelli.tex) は Veronese 部分環からの完全交叉の復元。別論文 [cubic-moduli-descent.tex](papers/cubic-moduli-descent.tex) は標識・降下・モジュライ、[mixed-sklyanin-cubics.tex](papers/mixed-sklyanin-cubics.tex) は具体的 PBW・混合族・判別・比較核。役割を維持し、証明本文を複製しない。
- 外部研究： [poisson-cubic](https://github.com/uedakazushi/poisson-cubic)、[cubic-quantization](https://github.com/uedakazushi/cubic-quantization)、[nc-cubic-threefold](https://github.com/uedakazushi/nc-cubic-threefold)、[nc-cubic2](https://github.com/uedakazushi/nc-cubic2)。特に `poisson-cubic` の `thm:pg-normal` は commit `9f91efa3465f18219c36c31750f1e66220faeaa7` の `papers/support/papers/sections/poisson_geometry.tex` に固定した未公表入力。適用条件を確認し、公開済み定理と混同しない。本稿では B=ambient、A=中心商、量子化稿では逆。外部 repo は通常読取り専用。詳細は [文献・外部入力](notes/literature.md) と [未解決外部入力](notes/unresolved_external_sources.md)。
- general な稠密開、very general、全固定幾何点、一般点・形式完備化・有限 Artin jet、Brauer–Severi ambient と split ambient、実 O(1) と偏極類を区別する。
- [計算再現](computations/README.md)、[検証範囲](notes/validation.md)。`python3 scripts/check_sources.py`、`python3 scripts/build_papers.py`。証明環境内の小見出しは節見出しコマンドでなく通常の太字とし、ソース検査で保証する。LuaLaTeX / latexmk、VS Code の LaTeX Workshop、PDF と SyncTeX の build 出力を保つ。実施不能な検証・認証・環境制約は明記する。

## 5. 共通原則と保存許可（研究固有の計画とは別）

研究全体の入口は [research-hub-okawa](https://github.com/uedakazushi/research-hub-okawa)。hub は概要・主要到達点・次の一手・優先順位・依存関係・再開先を置き、詳細は対象 repo を正本とする。GitHub 移行前は現行 bundle（組版済み PDF を含む）を承諾なく Library に保存する。移行後は main が正本であり定常二重保存は不要。push 不成功時の緊急保存・別途指示の場合のみ Library を使い、既存 Library ファイルを明示指示なしに削除しない。
共同研究では合意された共有範囲を守り、緊急保存も両者が認めた場所に限る。著者・公表・投稿の決定には両者の合意を要する。

- 数学的重要性、新規性、理解の深化、応用可能性、正確性、実現可能性を総合し、研究全体の価値を最大化するよう目標を柔軟に変更する。重要な変更は現方針として理由・解決済み範囲・未解決点を整理し、変更履歴を蓄積しない。
- 証明済み、追加仮定付き、証明未完成、予想、計算的観察を区別し、仮定・依存・証明所在を記す。既知結果と本研究の成果を区別し、新規性の未確認を明記する。誤りが判明したら依存する本文・要約・方針も更新し、有用な反例や本質的障害はノートに残す。
- 公表稿では重要な文献の一次資料を確認し、Introductionで仮定・範囲・貢献を比較する。未確認内容や書誌を推測しない。必要な識別子・参照箇所を残し、外部PDFの大量収録を避ける。
- GitHub 管理の主原稿は本文を持つ `papers/<リポジトリ名>.tex` とする。新規原稿・組版環境では research-hub の `papers/paper-template.tex`, `papers/README.md`, `.latexmkrc`, `.vscode/settings.json`, `.vscode/extensions.json` を参照し、有効な既存設定を保つ。改名時は input・文献・分割原稿の root・README・方針・PDF と SyncTeX の参照を整合させる。
- 原稿は現在の成果を理解しやすい順に構成する。版ごとの追記・補遺を積み重ねず、新しい内容は適切な場所へ統合する。未完成箇所を完成した定理として扱わない。標準は日本語LuaLaTeX、簡潔で内容を示すファイル名。
- 研究ノートは現在有効な知識に絞り、着想、計算、例・反例、失敗の本質、文献比較を保持する。論文の証明全文を重複しない。会話、実況、作業ログ、解決済み課題の経緯は残さない。
- 最新の一式だけから再開できるよう、方針・ノート・原稿・再現コード・入力を整合させる。過去のZIPや旧稿を取得することを再開の前提にしない。
- 履歴・重複・不要物を除去して軽量化し、数学的内容や検証可能性を削らない。現行の証明書・不可欠な入力・依存は保持する。固定のページ数・容量上限を目標にしない。
- 研究の区切りごとの生成・検証・保存は、ユーザーの再承諾を求めず実行する許可がある。**正本は指定された `uedakazushi/nc-cubic` の main**。通常の fast-forward 保存を用い、force push、PR、GitHub Actions、PDF/ZIP/中間生成物の追跡は行わない。既存の外部Git管理項目をLibraryへ重複保存せず、GitHub保存が失敗した場合だけLibraryを代替保存先とする。既存Libraryファイルの削除は別の操作であり、明示指示なしに行わない。
- 一式と主要文書に日付・版番号を付け、現行版だけを収録する。配布前に欠落、参照、必要な組版と計算を確認する。生成・検証・保存を別の状態として扱い、実際に確認したことだけを報告する。

研究の区切りでは、先に本repoを保存し、その内容に基づいて research-hub-okawa の該当項目を更新する。最新のhubを読み、他研究と並行変更を保持する。対象repoの保存・hub更新・数学的検証は別々に確認し、hubに未反映の項目があれば理由を報告する。詳細な証明・todoは本repoを正本とする。

長時間作業では15–30分を目安に区切り保存する。必要な計算・組版・参照の確認と、対象 repo、Library、hub の保存・反映の成否は別々に報告する。hub では他研究・並行変更を保持し、実質的変化なしの日付更新はしない。主原稿の具体的な正本は `papers/nc-cubic.tex`。独立した別稿は役割を明記し、軽量化を理由に重要な成果や証明を削除しない。
