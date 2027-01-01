# 非可換三次超曲面の可換実現とモジュライ

**共同研究プロジェクト：大川新之介・植田一石。** 個々の論文の著者は別途確定する。

2027-01-01 / v189。正本は本リポジトリの main。研究全体の入口は [research-hub-okawa](https://github.com/uedakazushi/research-hub-okawa)。

[研究方針](00_research_plan.md)から再開する。[研究と公表の計画案](notes/publication-plan.md)では、次数一三様体からの平滑化と対角量子三次三様体の実現判定を優先し、超曲面 Torelli 稿を並行して点検する。次に三次四様体の rotation と Clifford 族を扱う。以下の十四稿は現在の証明の所在を示す。公表単位・著者・投稿は未決定。

## 現在の問題と到達点

**[二次完全交叉の積と Eisenbud–Green–Harris 予想](papers/quadratic-products.tex)**　二次式の正則列の長さが六以下なら、これを含む任意の斉次イデアルの Hilbert 関数を変数の平方を含む単項式イデアルで実現できる。任意の変数数で同次数の五本までの斉次式に一次式を掛けたときの次元の下界と等号条件も与える。二次式二本の場合は Chen の問に答える。五本の下界は $5(n-e)-10$ で、等号には三次式による有理写像の基点を使う。二次式五本では、等号を正則列を選ぶ前の二次式の共通因子と商の条件で分類した。七変数の商の二次から三次への増大の上界も得た。七変数で三次式を六本加えるときは四次が十三次元以上増える。[証明の二つの経路と先行研究](notes/quadratic-products.md)・[有限体と部分集合族の検算](computations/verify_quadratic_products.py)。

**[三次四様体の実現数と Fourier–Mukai パートナー](papers/cubic-partners.tex)**　超越 Hodge 格子を指定し、これを持つ滑らかな三次四様体を数える。階数 $2\le r\le20$ で判別式の絶対値 $d$ が十分大きければ、実現性は局所条件で決まり、実現があればその個数は $d^{(21-r)/2+o(1)}$。Picard 数十二以上の捩れ K3 曲面の導来圏は $d$ が十分大きければ必ず実現し、十一には判別式非有界の反例がある。[自己同型群による重みを外し](papers/sections/partners_symmetry.tex)、巡回三重被覆となるものと分岐三様体を別に数える。[超越階数二十](papers/sections/partners_twenty.tex)で位数三の Hodge 等長写像があると、実現が一つでもあれば巡回被覆による実現もある。巡回である割合を全判別式で求め、[捩れ K3 曲面の表示](papers/sections/partners_twists.tex)に現れる Brauer 類の位数と[各位数の表示数](papers/sections/partners_flag_products.tex)も求める。$r\le19$ では捩れ K3 曲面による表示数と三次四様体による表示数の比は $d\to\infty$ で零に収束する。$r=20$ ではこの比は非有界である。$2\le r\le21$ で、捩れ K3 曲面の表示数と Brauer 類を忘れた曲面数の[最適な増大指数](papers/sections/partners_bounds.tex)を求める。[Hassett 因子でのモノドロミー](papers/sections/partners_divisors.tex)を求め、$27\mid d$ のときの個数の因子三を三点の置換で説明する。[捩れ K3 曲面への被覆](papers/sections/partners_cover.tex)の次数は一、二、三、六で、両方向で同じ圏を与える点を有理的に選べる条件を決定する。三次四様体と分岐三様体、偏極 K3 曲面のモジュライに任意有限個の解析開集合を指定し、これらの中に[同じ圏を同時に実現](papers/sections/partners_density.tex)する。一つの Picard 数二十の曲面の偏極を変えて、異なる次数のモジュライに指定した開集合を全て訪れることができる。超越階数二では、最小平方が発散することと[全ての表示が等分布すること](papers/sections/partners_limits.tex)が同値である。最小平方が一定なら実双曲空間の測度の混合となる。[無限遠の評価](papers/sections/partners_points.tex)と[二本の長さの比に依存しない円法](papers/sections/partners_circle.tex)を使う。階数三以上では、一つの周期を動かしたときの[全ての表示の分布](papers/sections/partners_equidistribution.tex)が不変測度に確率収束する条件を求める。三次四様体では階数二十まで常に収束し、二十一では相異なる素因子数の発散が必要十分である。分岐三様体を含まない[同時実現](papers/sections/partners_simultaneous.tex)は、全ての周期格子に原始的に入る格子を一つ見つければよい。[曲面上の Brauer 類の位数](papers/sections/partners_orders.tex)を指定した同時実現にも[有限個の合同条件](papers/sections/partners_congruences.tex)による判定を与える。常に可能な階数は、位数を指定すると十八まで、指定しなければ十九までで、[どちらも最良](papers/sections/partners_decision.tex)である。分岐三様体を含めると、それぞれ偶数階数十六と十八までで、[位数三の作用を保つ合同条件](papers/sections/partners_ball_glue.tex)を加える。[球の中で周期を動かす](papers/sections/partners_ball.tex)と超越階数二十で四様体全体に等分布する条件は、巡回被覆の割合が零に収束することである。さらに[有理的な三乗根の作用](papers/sections/partners_rational.tex)を五つの単因子で分類し、[分母の分布](papers/sections/partners_splitting.tex)から[等分布しない場合の極限](papers/sections/partners_mixture.tex)を求める。例えば直交補の尺度が二つの相異なる素数の積で両方が大きくなると、極限は全体の体積と巡回被覆の測度を一対三で混ぜたものになる。[質量と根の補正](notes/cubic-partners.md)・[直交群の検算](computations/verify_cubic_partners.py)・[ユニタリ群の検算](computations/verify_cubic_unitary.py)・[超越階数二十の検算](computations/verify_cubic_twenty.py)・[等方元の検算](computations/verify_cubic_flags.py)・[上界と下界の検算](computations/verify_cubic_bounds.py)・[被覆の検算](computations/verify_cubic_divisors.py)・[貼り合わせと鏡映の検算](computations/verify_cubic_density.py)・[極限測度の検算](computations/verify_cubic_limits.py)・[位数と合同の検算](computations/verify_cubic_orders.py)・[回転の検算](computations/verify_cubic_ball.py)・[分母の検算](computations/verify_cubic_denominators.py)・[最小指数での次数の検算](computations/verify_cubic_neighbors.py)・[置換群の核の検算](computations/verify_cubic_monodromy.py)。

**[完全交叉三様体の写像類群へのモノドロミー](papers/sections/homotopy_mapping.tex)**　全ての多重次数で向きを保つ写像類群への像を決定した。中間ホモトピー群に自明に作用する部分を円板に台を持つ元で割ると、位数が十二を割る巡回群となり、全ての約数が現れる。円板に台を持つ元はちょうど全ての有限商で消える元である。[関係式の判定](papers/sections/homotopy_thimbles.tex)・[可換化と分裂](papers/sections/homotopy_abelian.tex)・[証明の要点と先行研究](notes/mapping-class.md)・[計算](computations/verify_mapping.py)。

**[線型空間を指定した完全交叉の普遍族](papers/marked-complete-intersections.tex)**　七型で各次数に独立な条件を課せる最大数まで、線型空間を順序付きで指定した。関数体上の中間までの整 Chow 群と、許容正規関数の群を求めた。三次七様体では八個、五次三様体では二十本まで扱える。三つの二次式の五様体では七平面まで、中間 Jacobian の関数体上の点の整基底も決定した。[検証の要点](notes/marked.md) を参照。

**[奇数次元完全交叉の中間ホモトピー群](papers/complete-intersection-monodromy.tex)**　複素次元三以上で中間ホモトピー群のモノドロミーを決定し、ホモロジーへの射影が群として分裂する条件を求めた。線型空間を含む退化で消滅サイクルの唯一の関係を持ち上げ、根基での二次形式の値と平行移動を計算する。二つの二次式では偶数部分集合への置換が現れる。さらに有限な Fano 問題の七型で、線型空間を境界に取る相対ホモロジーへの整モノドロミーを決定した。線型空間の差と線型切断との差の Abel–Jacobi 像を同時に割る被覆は、二型で偶数で割る場合に限り二成分である。[証明の要点と先行研究](notes/homotopy.md)・[計算](computations/verify_homotopy.py)。

**[線型空間の差の外積](papers/cubic-cycles.tex)**　三次七様体と五種類の完全交叉 Calabi–Yau 三様体について、非常に一般の点で線型空間の差の外積の間の有理同値関係を、置換群の不変直線に絞った。対称部分では代数的同値でも同じ結論を得る。超曲面の二型ではちょうどこの直線が核となる。三次七様体の二乗で有理 Griffiths 群の Abel–Jacobi 核に次元51,677,427,815の部分空間を得た。有限被覆への底変更を許した Franchetta 性に関する予想への例も与える。[証明の要点と先行研究](notes/cubic-cycles.md)・[計算](computations/verify_cycles.py)。

**[三次七様体の圏](papers/cubic-sevenfold.tex)**　滑らかな三次七様体の三次元線型空間を、Kuznetsov 成分の単純対象のモジュライの開部分として実現した。特殊なファイバーも含めて対称障害理論があり、重み付き Euler 数は321,489である。一般の三次七様体では互いに直交する同数の三次元球面対象を得る。数値格子への作用は $\mathrm{SL}_2(\mathbb Z)$ 全体であり、全ての加法的不変量に自明に作用しながら数値的安定性条件の成分に自由に作用する可算無限階数の自由群を構成した。その非自明な元の圏論的エントロピーは全て正である。非常に一般の点で、線型空間の対象とその内部シフトの球面捻りが代数的 K 群に誘導する群は、階数642,976の自由アーベル群と特殊線型群の半直積である。完全関手の類を合成すると、対象の K 群への作用で消える階数51,677,427,815の中心を持つ群となる。この中心の非自明な元は、外積の代数的同値類でも検出される。[変形と球面捻り](notes/cubic-sevenfold.md)・[計算](computations/verify_sevenfold.py)。

**[完全交叉の有限な Fano 問題](papers/fano-monodromy.tex)**　一般の完全交叉上の線型空間が有限正個のとき、三次曲面の直線と二つの二次式の正次元線型空間を除き、任意標数で幾何学的モノドロミー群は全対称群になる。分岐因子の多重次数も計算した。三次七様体上の三次元線型空間では $\mathfrak S_{321489}$ であり、標数零での分岐因子の次数は34,169,688である。複素数体上、中間次元の一つ下の七型では、非常に一般の完全交叉で線型空間の差の Abel–Jacobi 像が独立である。三次七様体では321,488個の差が有理 Griffiths 群でも独立になる。[証明の要点と先行研究](notes/fano-monodromy.md)・[計算](computations/verify_fano_monodromy.py)。

**[第一論文（veronese-smoothing.tex）](papers/veronese-smoothing.tex)**　任意の滑らかな複素次数一 del Pezzo 三様体の Ku を滑らかな三次五様体の Ku へ平滑化する。全モジュライスタックの行列式直線束 λ の零切断の近傍で構成し、零切断上では普遍三様体の相対成分、穿孔側では三次五様体のモジュライへの表現可能なエタール射を得る。Serre 三重積の余核は零切断上の λ⁴ であり、普遍特殊圏を保つ直積上の同時平滑化は存在しない。[相対対角](papers/sections/determinant_smoothing.tex)・[相対比較](papers/sections/determinant_window.tex)・[重み付き対角](papers/sections/determinant_sectors.tex)・[同時平滑化](papers/sections/determinant_moduli.tex)・[独立検証と先行研究](notes/fivefold-audit.md)。

**一般の三次五様体を通る平滑化（§§12–17）**　一般の滑らかな三次五様体の完全偏極による表示はちょうど **245,162,889** 個ある。[完全旗による帰着](papers/sections/determinant_fivefold_degree.tex)と[一般次数の計算](papers/sections/determinant_fivefold_localization.tex)で求めた。[各表示を区別する定理](papers/sections/determinant_pencil.tex)により、同数の互いに同型でない次数一 del Pezzo 三様体から、この五様体を非零ファイバーの一つに持つ平滑化が得られる。特殊圏も互いに dg Morita 同値でない。全ての平滑化の個数は主張しない。六変数では[一般の三次四様体の表示](papers/sections/determinant_fourfold_degree.tex)はちょうど **24,555** 個で、対応する平面六次曲線は全て射影同値でない。Fermat 式上の枠は972点。[表示と下界](papers/sections/determinant_degree.tex)・[六点配置から得る表示](papers/sections/determinant_critical.tex)・[六変数の積分](computations/verify_fourfold_degree.py)・[七変数の積分](computations/verify_fivefold_degree.py)・[低い次元の項の別計算](notes/polar-flag.md)。係数を固定した方程式の束で、原点以外に現れる234個の特異値の置換については [別の検算とモノドロミー](notes/polar-pencil.md) を参照。

単独稿では補題2.7で生成次数による商を用いて相対回転を同定し、補題3.1で重み付き対角の固定成分と多項式の作用を導く。定理4.1では作用亜群上で比較を降下する。主定理1.1の分類は定理7.3で完結する。

**接触次数の分類（通読稿 §§5–7）**　[小拡大に沿う同値の持上げ](papers/sections/determinant_lifting.tex)と[標識付き Artin 変形・接触次数](papers/sections/determinant_deformations.tex)を収録。35変数の完備化が標識付き dg Morita 変形の同型類を表す。滑らかな因子に沿う法線束の公式から、直線束 N 上で接触次数 m の同時平滑化が存在する条件は Nᵐ ≃ λ と分かる。Pic は λ で生成され位数 300。可能な m は 300 と互いに素な正整数で、底は同型を除き一意。[三次式を復元する別証明](notes/contact-cubic.md)では方程式の法線次数 2m も扱う。原稿の証明と独立読解による検証であり、外部査読・形式証明は未実施。

**標識を忘れた比較と非一意性（§§8–9）**　[定理8.1](papers/sections/determinant_unmarked.tex) で、特殊圏の自己同値が形式変形に誘導する作用の像を三様体の自己同型群と同定した。[定理9.2・9.5](papers/sections/determinant_variation.tex) では、一般の三様体で三次式への持上げの33方向を区別する。全モジュライへの射影を固定すれば、可能な各 $(N,m)$ で任意の $L\ge1$ に対し、$34L$ 次元の代数族の各点を零切断の $2mL$ 次近傍で区別できる。[小行列式の検算](computations/verify_smoothing_lifts.py)。自己同値群の核は未決定。

**零切断全体での形式分類と代数性（§§10–11）**　[形式分類](papers/sections/determinant_relative.tex)では、射影を保つ比較で残るのは $T_{\mathfrak M}\otimes N^{-2j}$ の切断の列を $m$ 乗根の作用で割ったもの。零切断上で恒等な任意の底の形式同型を許すと、同じ $(N,m)$ で一意になる。[エタール近傍での実現](papers/sections/determinant_algebraic.tex)は係数の級数の代数性と同値であり、必要な近傍の次数に一様な上界はない。任意の有限次数で Zariski 開近傍上に実現できても、全次数ではエタール近傍でも実現できない例がある。[有限次数の検算](computations/verify_formal_smoothing.py)。代数族間の形式同値そのものの代数化は含まない。

**[中間 Jacobian の極限と一般 Torelli](papers/veronese-periods.tex)**　全ての滑らかな次数一 del Pezzo 三様体の主偏極中間 Jacobian が、滑らかな三次五様体の主偏極中間 Jacobian の極限となる。$\det D+uG=0$ の一周は整係数で $-1$、$u=t^2$ で偏極整 Hodge 構造の変動と主偏極の族が延びる。標識を取った周期写像は $u$ で階数35。[整格子](papers/sections/periods_cycles.tex)・[留数](papers/sections/periods_residues.tex)・[法微分](papers/sections/periods_differential.tex)・[持上げ](papers/sections/periods_lifts.tex)。

**周期像の境界（主定理 C）**　[接空間の一次延長](papers/sections/periods_prolongation.tex)が三様体の34方向を回収し、[この空間から三様体を復元](papers/sections/periods_torelli.tex)できる。三様体の周期像の閉包は三次五様体の像の閉包の因子だが、滑らかな両側の像の交わりは次元33以下。一般の三様体は主偏極中間 Jacobian から決まる。非常に一般の三様体では、どの滑らかな三次五様体の中間 Jacobian とも同種でない。[対応と同種写像](papers/sections/periods_isogenies.tex)・[検証範囲と未解決事項](notes/periods.md)。原稿での証明。形式証明・外部査読は未実施。

**[複数の対称行列式による平滑化と境界の横断](papers/sections/multiple_veronese_smoothing.tex)**　$N=6r+b\ge7$ 変数で、$r$ 個の対称行列式を独立に平滑化する。標識付き変形の底で可換三次実現の補集合は $t_1\cdots t_r=0$ の単純正規交叉因子になる。交わる成分の個数は、回転を指定せず $HH^2\otimes HH^2\to HH^4$ から復元できる。これにより全ての次元 $n\ge5$ に、可換三次の成分と変形連結でありながら可換三次では実現できない例を得る。[構成と検証範囲](notes/multiple-veronese.md)・[十二変数の検算](computations/verify_multiple_veronese.py)。

**[境界の圏から重み付き式を復元する](papers/sections/multiple_veronese_marking.tex)**　回転を保つ同値の下で次数四までの自然変換の積が重み付き式を座標変換まで決める。標識変更による作用の像は式の安定化群をスカラー $\mu_3$ で割ったもので、各法線には三変数の座標変換の行列式が作用する。$3\nmid N$ なら回転の指定を外せる。$3\mid N$ でも、同じ圏を与える式の同型類の個数と変形の底への作用の位数の積は $N$ だけで抑えられる。

**[任意の対角交換係数での可換実現](papers/sections/all_diagonal_graph.tex)**　複素数体上の $N\ge5$ 変数、非零中心三次式、全 coherent 圏が proper とする。無標識でも六変数を除き、三捩れの変更後に交換行列が三乗根の奇数長巡回、符号三角形、零列に分かれ、各符号三角形の三変数の積が現れることが必要十分。特に全交換係数は六乗根となり、番号付きの規格化した行列は一意である。[回転付きの判定](papers/sections/all_diagonal_rotation.tex)では全 $N$ で変更前の行列を使う。$3\nmid N$ の無標識判定には Serre 関手の三乗と、そこから作る自己同値への一次変換・二次関係を使える。[証明の点検](notes/diagonal-graph.md)・[入力方法](computations/README.md)・[判定器](computations/verify_diagonal_rotation.py)。

**[反転のグラフからの三角形の復元](papers/sections/all_diagonal_matching.tex)**　$N=3k\ge15$ の無標識の可換実現では、六座標で完全マッチングが一意となり、四座標と二座標の重複度を孤立点数で抑えられる。二座標での等号一つから奇数成分全体を置換で記述できる。多重辺を持つ星では、六つの葉が作る定数分子が矛盾を与える。[四座標と六座標](notes/diagonal-matching.md)・[三辺の六端点への帰着](notes/diagonal-three-edges.md)・[二座標の等号と二成分](notes/diagonal-pair.md)・[一成分の検算](computations/verify_diagonal_graph.py)。

**[混合型での双対群の作用](papers/sections/all_diagonal_effective.tex)**　$N=3k\ge15$ では、交換係数の位数を制限せず、回転を指定しない可換実現に対する必要条件を得た。二準素部分の双対の変形空間への作用は符号であり、可換側の一次式に現れる非零の重みはもとの二座標の反転である。二準素部分が非零なら作用は非自明である。[証明の要点](notes/diagonal-effective.md)・[二つの重複度の検算](computations/verify_diagonal_effective.py)。

**[三と互いに素な位数の交換係数](papers/sections/all_diagonal_coprime.tex)**　上の非零性と proper 性の下で、双対群は $N\ge5$ の全てで Hochschild ホモロジーに忠実に作用する。六変数を除き、回転を指定しない可換三次による実現の必要十分条件は、交換係数が全て符号で、グラフが孤立点と三角形の直和であり、各三角形の三つの変数の積が現れることである。二準素部分の位数や階数に制限はない。[証明の要点](notes/diagonal-cubics.md)・[文字和と次元の検算](computations/verify_diagonal_coprime.py)。

**[十二変数の全ての対角交換係数](papers/sections/all_diagonal_twelve.tex)**　上の非零性と proper 性の下で、$(\dim HH_4,\dim HH_2)=(1,220)$ が三次十様体の Ku との変形連結性を判定する。さらに $HH^2$ 同士の積の双対像で階数二以下の形式が張る空間の次元は $0,20,39$ で、零のときに限り可換実現がある。$\dim HH_4=1$ の下で $\dim HH_2>220$ となるのは、許された変更と置換を除き、五頂点の完全グラフと七つの孤立点の符号型だけで、値は340。[計算の再現](computations/README.md)・[証明の点検](notes/diagonal-cubics.md)。

**[符号三角形と奇数位数の係数の混在](papers/sections/all_diagonal_triangles.tex)**　二準素部分が符号三角形と孤立頂点の直和なら、奇数成分は任意でよい。[六座標の留数](papers/sections/all_diagonal_mixed.tex)から積を中心に移せる条件を導き、$N\ne6$ で変形連結性を奇数成分の一列を使って判定する。可換実現にはさらに各積の係数が非零であることが必要十分。六変数で二成分が非零なら、$\dim HH_2=1$ だけで無標識実現が決まる。[判定器](computations/verify_diagonal_rotation.py)は原点を移す前の行列を受け取る。

**[奇数位数の対角交換型](papers/sections/all_diagonal_odd.tex)**　全ての交換係数が奇数位数なら、$N\ge5$, $N\ne6$ で変形連結性、可換三次による実現、下記の一つまたは二つの Hochschild 数の条件は同値である。いずれかの係数が三乗根でなければ成立しない。六変数では $\dim HH_2=1$ の時点で三乗根の場合に帰着する。[検算](computations/verify_diagonal_odd.py)は留数を二通りに数える。

**[三乗根で交換する三次超曲面の可換実現](papers/diagonal-cubics.tex)**　$N\ge5$ 変数の量子多項式環の非零中心三次商で、全 coherent 圏が proper とする。$N=3k+2$ なら $\dim HH_k=N$、$N=3k+1$ なら $\dim HH_{k-1}=\binom N2$ が可換な三次超曲面の残余圏と同値となる必要十分条件である。$N=3k\ge9$ でも $(\dim HH_k,\dim HH_{k-2})=(1,\binom N3)$ が必要十分となる。規格化した交換行列の Cayley 変換が置換から来る条件と同値である。回転と三乗周期を保つ同値は全 $N$ で規格化前の行列から判定できる。[監査](notes/diagonal-cubics.md)・[五変数と七変数の全数検査](computations/verify_diagonal_permutation.py)。

**[符号型の無標識実現](papers/sections/sign_twenty_one.tex)**　全ての $N\ge5$ で判定できる。非零中心三次式と全 coherent 圏の proper 性を仮定する。必要十分条件は、グラフが孤立頂点と三角形の直和であり、六変数以外は全ての三角形で三変数の積が現れること。六変数の例外は判別式14の実現による。二十一変数では $\dim HH_7=1$ と Euler 数の一致の組が変形連結性を判定する。[再現](computations/README.md)・[判定器](computations/verify_diagonal_rotation.py)。

**[符号で交換する場合の変形連結性](papers/sections/sign_euler.tex)**　$5\le N\le19$ または符号行列の二進階数が六以下なら、Hochschild の Euler 数が $(8+(-2)^N)/3$ となること、可換三次の Ku との変形連結性、グラフが孤立頂点と三角形の直和であることが同値。六変数を除き、各三角形の三変数の積が式にあれば可換三次の Ku として実現でき、一つでも欠ければできない。Euler 数の公式は符号以外の係数にも適用できる。[検算](computations/verify_diagonal_euler.py)・[有限表](computations/verify_sign_euler.cpp)。

**[Veronese 部分環と超曲面の Torelli 定理](papers/cubic-torelli.tex)**　$d\ge3$、$N(d-2)>4d-2$ とする。$N$ 変数の $d-1$ 次式 $N$ 本による Artin 完全交叉を、$d$ の倍数次の部分環から復元する。[定理1.2・6.18](papers/sections/torelli_higher_weights.tex)で指定した同型を $\mu_d$ を除いて一意に持ち上げ、次数付き可換代数のモジュライへのアフィンな開埋込みを得る。[§6 後半](notes/torelli-weights.md)は乗法を記録する部分空間の半安定な極限を使う。$d\mid N$ なら滑らかな複素 $d$ 次超曲面は無限小 Hodge 変動から決まり、非常に一般のものは原始有理 Hodge 構造から決まる。$N=d\ge6$ の Calabi–Yau 超曲面を含む。さらに[定理6.23](papers/sections/torelli_spectrum.tex)・[定理6.24](papers/sections/torelli_five_variables.tex)では三次七様体と五次三様体を扱う。この二例の無限小変動では一方に Fermat 点を含む開条件を課す。[定理1.4](notes/torelli-calabi-yau.md)では長さを制限した非零の原始整 Hodge 写像が、一方の Zariski 開条件の下で射影同型の整数倍であることを示す。非常に一般の点での有理 Torelli は [Lin–Zhang の問1.6](https://arxiv.org/abs/2611.05915v1) の全範囲で成立する。$3\le d\le N,\ N\ge5$ で三次四様体を除いて、全ての滑らかな点で回転を指定しない Ku（$d=N$ では導来圏）から復元できる。三次の $N=3k\ge9$ では[主稿 §30.18](papers/sections/torelli_boundary.tex)で同値の変形への作用、複数の行列式の境界での一意性と、符号型での無標識実現判定まで得る。[証明の点検](notes/cubic-torelli.md)・[bar 複体](computations/verify_torelli_bar.py)・[判別式](computations/verify_torelli_rank_one.py)・[入射対応](computations/verify_torelli_incidence.py)・[大きい部分空間の積](computations/verify_torelli_lifting.py)・[§6の三次の重み](computations/verify_torelli_weights.py)・[四次の重み](computations/verify_torelli_quartic_weights.py)・[五次以上の比較](computations/verify_torelli_higher_weights.py)・[等号の分類](notes/torelli-spectrum.md)・[包含行列](computations/verify_torelli_spectrum.py)・[五変数の検算](computations/verify_torelli_five_variables.py)・[§7の階数表](computations/verify_torelli_socle.py)・[§8の階数表](computations/verify_torelli_support.py)・[§9の階数表](computations/verify_torelli_filtered.cpp)・[§10の二つの階数表](computations/README.md)・[§11の三次式の消去](computations/verify_torelli_cubic_global.cpp)・[対称性](computations/verify_torelli_cubic_local.cpp)。

**[九変数での連続対称性](papers/sections/torelli_nonscalar.tex)**　二次完全交叉 $A$ の三次 Veronese 部分環 $B$ に次数零の導分が二次元以上あれば、$B$ の任意の表示を $\mu_3$ を除いて一意に復元できる。[定理12.6の証明](notes/torelli-spectrum.md)では、三次の重みから一次の重みと[最小重みによる濾過](papers/sections/torelli_lowest.tex)を復元する。[例12.13](papers/sections/torelli_multiflag.tex)でテンソル積にも滑らかな三次式の勾配にも由来しない105次元の族を得る。[導分と積の検算](computations/verify_torelli_weights_nine.py)。

**[二本の一次式からの復元](papers/sections/torelli_two_lines.tex)**　九変数の表示の同型 $\phi$ について、独立な二本の一次式の像を比例を除き指定する。像で割った先の四次が消えれば、$y_2\phi(x_1u)=y_1\phi(x_2u)$ が全ての二次式 $u$ に対して成り立つことが持上げの必要十分条件である。[証明と適用範囲](notes/torelli-bilinear.md)・[滑らかな例と対称性の検算](computations/verify_torelli_two_lines.py)。

**[次数と変数数を指定しない同値](papers/sections/torelli_unmarked.tex)**　$N\ge2,\ d\ge3$ の滑らかな複素超曲面について、次数付き行列因子化の圏を内部シフトの指定なしに分類する。四次 K3 曲面と三次四様体の成分の間では、同じ種類どうしも含め、整 Mukai 格子の Hodge 等長同型が同値の必要十分条件となる。その他では圏から次数、変数数、射影同型類まで復元する。$d>N$ でも互いに素の仮定はない。二変数四次と三変数六次では Serre 関手から二重被覆と被覆対合を取り出す。[証明の点検と先行結果](notes/torelli-unmarked.md)・[数値不変量の検算](computations/verify_torelli_parameters.py)。

**[回転と整格子](papers/sections/torelli_lattice.tex)**　$N\ge2,d\ge3$ の滑らかな超曲面の次数付き行列因子化について、原始部分を除いた階数 $d-1$ の Euler 形式を決定した。[内部シフトを保つ同値](papers/sections/torelli_sum.tex)の全位相的 $K$ 群への作用は射影同型、一斉符号、内部シフトの冪の積である。$h=\gcd(N,d)=1$ なら全ての同値に適用できる。$N\ge4$、三次曲面を除き、非常に一般の点では [Hodge 等長群](papers/sections/torelli_isometries.tex) が有限である必要十分条件は $h=1$ または $N/h$ が偶数であること。$h=1$ で同値の誘導する部分群の指数は偶数変数で一、奇数変数で二。[証明と計算の対応](notes/cubic-torelli.md)・[整数係数の検算](computations/verify_torelli_lattice.py)。

**[同値核の族](papers/sections/torelli_equivalence.tex)と[原始整格子](papers/sections/torelli_primitive.tex)**　$3\le d\le N$、$N\ge5$、三次四様体を除く。回転を指定しない成分の同値は、超平面類の部分と原始部分を分け、原始部分に偏極付き整 Hodge 同型を与える。これは射影同型を復元できるかどうかに依存しない。この全範囲で同値の $\mathrm{HH}^2$ 上の作用を実現する射影同型が一意に決まり、原始部分での作用はその符号倍となる。核の同型類から射影同型への写像はエタールで、非被約な底への変更と合成にも両立する。

**[二つの双対と小行列式による復元](papers/sections/torelli_residues.tex)**　$d\nmid 2N$、$N(d-2)\ge2d$ でも全ての同型が持ち上がる。開埋込みにはさらに $N(d-2)>4d-2$ を使う。[§6 後半の重み](papers/sections/torelli_weights.tex)と合わせて三次の $N\ge7$ で任意の二次完全交叉について残るのは $N=9$ でスカラーを除く自己同型群が有限の場合。十二変数での[双線型関係](notes/torelli-bilinear.md)の次元は78である。$N\ge4$、$d\nmid N$ で三次曲面を除くと、[無限小 Hodge 変動](papers/sections/torelli_applications.tex)の端の一つまたは二つの乗法で、全ての点で Jacobian 環と接空間の同型を復元する。特に四次の $N=4k+2$ でも一般性・完全対の保存を仮定しない。$d\nmid N$ での非常に一般の有理 Torelli と Fano の場合の圏論的 Torelli は既知である。[既知の結果との比較](notes/cubic-torelli.md)・[剰余次数の検算](computations/verify_torelli_residues.py)。

**[Veronese 部分環と回転を忘れた同値](papers/sections/cubic_veronese_recovery.tex)**　$N$ 本の $(d-1)$ 次式の Artin 完全交叉を $d$ 次ごとに残した環について、$N(d-2)\ge2d+1$ ならその多項式構造は無限小剛性を持ち、変数変換を除いて一様に有限。二次完全交叉の三次 Veronese 部分環で $N\ge9$、元の環が非自明なテンソル積なら、全ての表示とその間の同型を復元できる。$N=3k\ge9$ の滑らかな分離和の三次超曲面では、Ku の任意の同値が標識付き変形に与える作用は一意な射影線型同型による。[範囲と文献](notes/veronese-recovery.md)・[接空間の検算](computations/verify_cubic_veronese.py)。

**[符号型の双対群と座標変換](papers/sections/sign_character.tex)**　全 $N\ge5$ で、双対群の各対合を可換三次の射影自己同型まで変形できることと、グラフが孤立点と三角形の直和であることが同値。双対群の交代跡だけでこの条件が決まる。$N=3k\ge9$ で、各対合の $HH^2$ 上の作用が座標変換から来るような可換実現は、各三角形で三変数の積も現れるとき、かつそのときに限る。[証明の要点と適用範囲](notes/diagonal-cubics.md)・[検算](computations/verify_sign_character.py)。

**[一般の対角交換係数での七様体の分類](papers/sections/all_diagonal_nine.tex)**　九変数では $(\dim HH_3,\dim HH_1)=(1,84)$ が滑らかな三次七様体の Ku との変形連結性を判定する。このとき $HH^2$ 同士の積に双対な空間に非零の階数二以下の形式がなければ可換三次、あれば三変数の平方と別の三変数で書ける重み付き式の成分となる。後者の族は35次元。[証明の入力](notes/diagonal-cubics.md)・[有限検算](computations/verify_diagonal_nine.py)。

**[一般の対角交換係数での五様体の分類](papers/sections/all_diagonal_low.tex)**　七変数の非零中心三次商で全 coherent 圏が proper なら、残余圏の $\dim HH_1$ は21以下。等号は可換三次五様体の Ku との変形連結性を判定する。その中で Serre 関手から作る三重積の階数35が可換三次実現を、34が特別な次数一 del Pezzo 三様体の Ku を判定し、積の核が圏を分類する。後者の標的は次元13。六変数で $\dim HH_2=1$ なら、三乗根型か三座標の偶符号型へ帰着する。[重みと有限計算](notes/diagonal-cubics.md)・[再現](computations/verify_diagonal_low.py)。

**[平面二重被覆から三次四様体を得る](papers/sections/double_plane_cubic.tex)**　滑らかな平面六次曲線で分岐する K3 曲面で、直線の引戻しを保つシンプレクティックな Klein 四元群の作用があれば、その導来圏は判別式14の滑らかな三次四様体の Ku で実現できる。Picard 数を制限しない。これにより六変数の符号型では積が消える場合も、回転を指定しなければ可換実現できる。[格子](computations/verify_double_plane_lattice.cpp)と[組合せ](computations/verify_double_plane_grid.cpp)の整数計算を使う。

**[超越格子から三次四様体を数える](papers/sections/diagonal_discriminant.tex)**　符号 $(2,4)$、判別群 $(\mathbb Z/3)^3\oplus\mathbb Z/9$ の超越 Hodge 格子で、位数九の元の平方の九倍が法三で二なら可換実現なし、一ならちょうど三つの滑らかな三次四様体がある。三つは有理的で、残余圏が互いに同値である。[自己同型群と個数](papers/sections/diagonal_partners.tex)では特殊な周期も含め、超越階数は六に固定する。位数三の Hodge 等長写像があると、三つの実現で巡回三重被覆の被覆群の個数は1・1・2であり、二つの一変数三次式の同時分離は残余圏の同値で保たれない。

**[四係数の族での可換実現](papers/sections/diagonal_family.tex)**　六変数の負符号の型 $(4,2)$ で、滑らかな被覆の全ての点が射影 K3 曲面の導来圏を与える。非常に一般の点は可換実現を持たず、実現を三つ以上持つ点も解析的に稠密である。実現領域は構成可能でない。[素数位数の同変化](papers/sections/diagonal_prime.tex)・[周期超平面](papers/sections/diagonal_special.tex)・[整格子の検算](computations/verify_diagonal_family.py)。[主稿系30.91](papers/sections/all_diagonal_graph.tex) により、六変数の全ての対角係数で、変形連結性は $(\dim HH_2,\dim HH_1)=(1,0)$ と同値になる。

**[三次四様体の反例](papers/sections/diagonal_k3.tex)**　$r=e_1-e_3,\ s=e_2-e_4,\ D=rs^t-sr^t$ と六変数 Fermat 式から判別式3の K3 曲面の導来圏を得た。この圏は可換三次四様体の Ku と連結な smooth proper 族に入るが、どの滑らかな可換三次四様体の Ku とも同値でない。数値格子のどの $A_2$ の直交補にも平方 $-2$ の元が残る。[六変数の分類](papers/sections/diagonal_six.tex)・[二つの格子計算と参照箇所](notes/diagonal-cubics.md)・[有限検算](computations/verify_diagonal_k3.py)。

任意の滑らかな非可換三次超曲面が同次元の可換三次超曲面の Ku と同値になるという旧全称予想は、三次元の量子 Fermat 型反例と、smooth proper な圏族で変形連結な各次元 $n\ge4$ の反例によって否定された。現在の目標は **可換実現可能なクラスの内在的特徴付けと実現領域の決定** である。

複素数体上、次元 $n\ge2$ の滑らかな可換三次の Ku を、抽象的な smooth proper dg 圏の中で認識する条件を得た。一つの対象とその二つの回転が厚生成し、整合的な三乗周期の下で軌道自己射の積が外積代数となり、自己三重 Massey 積が滑らかな三次式を与えることが必要十分である。この式が比較先を定め、生成対象の双加群が実同値を与える。五次元では回転も Serre 関手で指定できる。[認識定理と比較核](papers/sections/cubic_orbit_generator.tex)

別に、半安定モデル上の指定核を調べると、比較核を一つの線束で左 mutation すると、元の行列式障害が消え、半安定特殊ファイバーの二成分の和への完全忠実な関手を得る。指定した埋込みを保つと、残る成分では階数零の対象の行列式に次数の不一致が生じる。[二成分上の実核と延長障害](papers/sections/veronese_boundary_mutation.tex)

可換三次五様体、次数一 del Pezzo 三様体、偶符号五様体の滑らかな残余圏を合わせると、Serre 自然変換の三重積の核から同値類と比較先の方程式を復元できる。三重積の階数が 35 なら三次五様体、34 なら次数一三様体である。偶符号族でこの階数が落ちる因子は重複度一で、次数一三様体の被覆対合を持ち上げる形式変形に横断する。[判定・復元・形式変形](papers/sections/fivefold_triple_kernel.tex)

三次元・五次元反例と対角三様体の肯定比較について、主要な圏論的依存を原典と照合し、独立な固定点・乗法計算と生成対象の証明を記録した。指定された Sklyanin / Clifford 族での環による判定に加え、抽象圏では上記の周期付き生成対象を使える。任意の圏で Serre 自然変換環の条件からその対象が存在するか、一般の混合族で核を大域的に降下できるかは未解決である。[監査の項目と根拠](notes/validation.md)

偶符号五様体族では全自然変換環が完全交叉であることが可換実現の必要十分条件となる。非実現点でも環は Gorenstein で、環から重み付き六次式を復元できる。すべての滑らかな零係数点で、復元した六次式から次数一 del Pezzo 三様体とその残余圏への実比較核が得られ、環の次数付き同型は、偶符号族と滑らかな可換三次五様体の Ku の合併で圏同値の必要十分条件になる。Hesse 切片では $\kappa^3=-27$ を除く各値が非実現圏の同値類一つに対応する。[最小関係・復元・実核](papers/sections/even_sign_sextic.tex)

三次元の量子 Fermat 型では、全滑らかな中心三次商の残余圏で $(\dim HH_1,\dim HH_0)=(1,10)$ を、位数 27 の中心拡大に対する通常の固定点公式からも得た。[二つの固定点計算](papers/sections/quantum_fermat_obstruction.tex)

五次元の例では全次数の自然変換空間の Hilbert 級数も可換側と一致し、三重積の階数が原点を区別する。偶符号族の全滑らかな零係数被覆で、一次生成部分から漏れるのは次数三と四に各一元であり、一つの三次生成元を加えれば全環を得る。非零係数での比較の生成対象と、五次元族の相対残余射影が各ファイバーの全残余圏を与えることも主稿で確認した。[原典との照合範囲](notes/validation.md)

四中心変数の偶符号五様体では、滑らかな被覆の全係数で、Serre 自然変換の二次関係の射影共通零点が空であることが可換実現の必要十分条件になる。特定の非実現ファイバーではこのスキームは Veronese 曲面の平方零拡大である。[二次関係の決定](papers/sections/narrow_fivefold_cubic_product.tex)

五変数の対角量子多項式環の中心三次商で全 coherent 圏が smooth proper なら、残余圏の HH₁ 次元が五であることは滑らかな可換三次三様体による実現の必要十分条件である。[各型の実同値への帰着](papers/sections/narrow_diagonal_clifford.tex)

三角形型では三変数部分の係数と二変数三次の判別式から全 smooth proper 領域が決まり、楕円因子の比較線束は二つの変曲点の差で書ける。[係数判別と比較線束](papers/sections/narrow_quantum_threefolds.tex)

巡回五頂点型で使う一対輸送の指標恒等式は、固定点の原始留数を積に書き、動く二座標の有限 Fourier 変換を取ることで証明できる。[輸送と周期の証明](papers/sections/narrow_fermat_root_equivalence.tex)

二楕円因子と一中心の分離五様体は非順序の j 対で無標識分類される。線型結合切片の二次関係から分離型を判定でき、境界が Fermat 二因子でも全ての非零 j を持つ対 {0,j} が現れる。[証明と条件](papers/sections/two_elliptic_fivefold_relations.tex)

任意の二つの固定 Sklyanin 因子からの一中心族を、既に可換実現を持つ五様体の二次関係から復元した三次式の二平面条件で認識できる。この軌跡の余次元は方程式空間で曲線型固定なら 23、両型可変なら 21。同一二因子の二パラメータ切片では、分離型と同値な係数は三点を除いた放物線になる。[純二次結合の判定](papers/sections/two_elliptic_fivefold_relations.tex)

研究の優先順位は **P0：反例の独立監査 → P1：可換実現の内在的特徴付け → P2：実現領域・比較核・降下 → P3：公表単位の再設計と推敲** とする。詳細・着手方法は `00_research_plan.md` を正本とする。

## 読む順序

| 資料 | 役割 |
|---|---|
| [研究方針](00_research_plan.md) | 目標・主要到達点・優先課題 |
| [研究ノート](notes/research_notes.md) | 主題別の補足、着想、障害、証明所在 |
| [検証範囲](notes/validation.md) | 計算・独立読解・組版等の実施範囲と未確認事項 |
| [計算の再現](computations/README.md) | 実行手順・証明書・外部入力 |
| [AGENTS.md](AGENTS.md) | 作業・保存規約 |

## 公表用原稿

| 原稿 | 内容 |
|---|---|
| [veronese-smoothing.tex](papers/veronese-smoothing.tex) | 第一論文。次数一 del Pezzo 三様体から三次五様体への同時平滑化、接触次数と形式同型類の分類、代数性、一般ファイバー。 |
| [veronese-periods.tex](papers/veronese-periods.tex) | 極限の整 Hodge 構造、主偏極中間 Jacobian、周期の法微分と持上げの比較。単独で読める。 |
| [diagonal-cubics.tex](papers/diagonal-cubics.tex) | 三乗根交換型の Hochschild 数による判定、奇数長の巡回からの同値の構成、回転付き可換実現、四次元の反例、実現数、実現領域が構成可能でない族。単独で読める。 |
| [cubic-partners.tex](papers/cubic-partners.tex) | 超越格子による三次四様体の実現数、標識付きの質量、局所障害と階数の境界、自己同型と巡回三重被覆、捩れ K3 曲面の個数、Hassett 因子の対応とモノドロミー、曲面上の位数を指定した同時実現の有限判定、階数二の極限測度、周期を共有する表示の等分布、分岐三様体への制限、有理的な三乗根による極限測度、巡回被覆への最小指数の対応と等分布、両方向のモノドロミーと Galois 閉包。 |
| [marked-complete-intersections.tex](papers/marked-complete-intersections.tex) | 七型の普遍族での Chow 群、許容正規関数、中間 Jacobian の有理点。 |
| [complete-intersection-monodromy.tex](papers/complete-intersection-monodromy.tex) | 奇数次元の中間ホモトピー群、節点の整関係、二次形式、平行移動と群拡大の分裂、相対ホモロジーと Abel–Jacobi 像の割り算、三様体の写像類群への像・有限剰余・可換化。 |
| [cubic-cycles.tex](papers/cubic-cycles.tex) | 六型での外積の関係、二つの分岐の仕方と無限小不変量、対角の切断と有限被覆。 |
| [cubic-sevenfold.tex](papers/cubic-sevenfold.tex) | 三次元線型空間と単純対象、対称障害理論、接空間の次元と局所長。球面捻り、安定性条件の連結成分、エントロピーと代数的 K 群、完全関手の類と中心。 |
| [fano-monodromy.tex](papers/fano-monodromy.tex) | 完全交叉上の線型空間の置換群と分岐因子。一般の鉛筆、Abel–Jacobi 写像と Griffiths 群。 |
| [quadratic-products.tex](papers/quadratic-products.tex) | 二次完全交叉で五本までの積の次元と等号、Chen の問、長さ六以下の二次式の正則列での Eisenbud–Green–Harris 予想、七変数では中央の一段のうち五つの本数に還元。 |
| [cubic-torelli.tex](papers/cubic-torelli.tex) | 完全交叉の Veronese 部分環の同型とモジュライ、九変数での重みと二本の一次式。超曲面の無限小変動、一般有理 Torelli、圏論的 Torelli。分離和と同値の整格子への作用。 |
| [nc-cubic.tex](papers/nc-cubic.tex) | 主原稿。可換実現、三次元・五次元反例、内在的判定、実現 locus |
| [cubic-moduli-descent.tex](papers/cubic-moduli-descent.tex) | 標識、中心作用、相対積、比較核の降下・モジュライ |
| [mixed-sklyanin-cubics.tex](papers/mixed-sklyanin-cubics.tex) | 因子別 PBW、混合 Sklyanin / Clifford 族、判別、比較核 |

本文は各主原稿と `papers/sections/` に置く。管理文書に証明を再録しない。外部の未公表入力は [一次資料・外部入力](notes/literature.md) と [未解決外部入力](notes/unresolved_external_sources.md) を参照する。

## 再生成

リポジトリのルートで実行する。必要環境は LuaLaTeX、latexmk、LuaTeX-ja、AMS、hyperref、xr-hyper、etoolbox、enumitem、booktabs、needspace、和文フォント（Noto Serif CJK または Harano Aji）、Python 3・NumPy・SymPy、必要に応じ C++17 コンパイラ（GCC または Clang）。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/check_sources.py
python3 scripts/build_smoothing.py
latexmk papers/veronese-periods.tex
latexmk papers/diagonal-cubics.tex
latexmk papers/cubic-torelli.tex
latexmk papers/quadratic-products.tex
latexmk papers/fano-monodromy.tex
latexmk papers/cubic-sevenfold.tex
latexmk papers/cubic-cycles.tex
latexmk papers/complete-intersection-monodromy.tex
latexmk papers/marked-complete-intersections.tex
python3 scripts/build_papers.py
```

第一論文は `latexmk papers/veronese-smoothing.tex` または `python3 scripts/build_smoothing.py` で直接組版する。他稿の aux を必要とせず、`build/veronese-smoothing.pdf` と SyncTeX を出力する。本文は `papers/sections/determinant_*.tex`、文献は `papers/common/veronese-smoothing-references.tex` に置く。主稿からは V の略号で参照する。VS Code で第一論文だけを組版する場合は `papers/veronese-smoothing.tex` を開き、レシピ「LuaLaTeX (latexmk)」を選ぶ。

周期稿は `latexmk papers/veronese-periods.tex` で単独組版できる。分割ソースは `papers/sections/periods_*.tex`、文献は `papers/common/veronese-periods-references.tex`、出力は `build/veronese-periods.pdf` と SyncTeX である。

三乗根交換稿は `latexmk papers/diagonal-cubics.tex` で単独組版できる。分割ソースは `papers/sections/diagonal_*.tex`、文献は `papers/common/diagonal-cubics-references.tex`、出力は `build/diagonal-cubics.pdf` と SyncTeX である。

超曲面 Torelli 稿は `latexmk papers/cubic-torelli.tex` で単独組版できる。主稿からは T の略号で参照する。

二次完全交叉の積稿は `latexmk papers/quadratic-products.tex` で単独組版できる。分割ソースは `papers/sections/products_*.tex`、文献は `papers/common/products-references.tex` である。

三次四様体の実現数稿は `latexmk papers/cubic-partners.tex` で単独組版できる。分割ソースは `papers/sections/partners_*.tex`、文献は `papers/common/partners-references.tex` である。

線型空間指定稿は `latexmk papers/marked-complete-intersections.tex` で単独組版できる。分割ソースは `papers/sections/marked_*.tex`、文献は `papers/common/marked-references.tex` である。

中間ホモトピー稿は `latexmk papers/complete-intersection-monodromy.tex` で単独組版できる。分割ソースは `papers/sections/homotopy_*.tex`、文献は `papers/common/homotopy-references.tex` である。

外積稿は `latexmk papers/cubic-cycles.tex` で単独組版できる。分割ソースは `papers/sections/cycles_*.tex`、文献は `papers/common/cycles-references.tex` である。

三次七様体稿は `latexmk papers/cubic-sevenfold.tex` で単独組版できる。分割ソースは `papers/sections/sevenfold_*.tex`、文献は `papers/common/sevenfold-references.tex` である。

Fano モノドロミー稿は `latexmk papers/fano-monodromy.tex` で単独組版できる。

十四稿の PDF・SyncTeX は `build/` に生成する。相互参照の収束を含む十四稿組版には `build_papers.py` を用い、VS Code の LaTeX Workshop でも同じビルド設定を用いる。証明環境内の小見出しには `\paragraph` 等の節見出しコマンドを使わず、`\textbf{...}\enspace` を用いる（`check_sources.py` で検査）。個別稿の初回組版で他稿への参照が未解決の場合は十二稿組版を行う。PDF・中間生成物は Git に含めない。個別検算・証明書再生成は [計算の再現](computations/README.md) に従う。証明記載と計算確認・独立監査・組版確認は区別し、実施範囲は [検証範囲](notes/validation.md) に記す。
