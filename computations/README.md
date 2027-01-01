# 計算の再現

2027-01-01 / v189。実行はリポジトリのルートから。有限代数の計算は原稿の圏論的証明全体を自動的に検証するものではない。検算の仮定・結果・実行済み範囲は [検証範囲](../notes/validation.md)、主張の正本は [論文一覧](../README.md)。

## 二次完全交叉の積

`python3 computations/verify_quadratic_products.py` は Python 3.10 以上の標準ライブラリで [独立稿](../papers/quadratic-products.tex)の有限例を検算する。六頂点までの各次数で全ての部分集合族を走査し、余辞書式順序の影と補集合、千辺までの増分を調べる。七頂点の全グラフの三角形、六頂点の全誘導部分グラフへの制限を調べ、四本の数値評価と一次式で割った後の表を照合する。二元体で四変数の三角形の形の関係式全16系、五～九変数の標本、二行四列の小行列式で得る八変数の例で積の階数を消去法で求める。七変数の中央では初切片を直接列挙し、変数数の証明の表と反例の必要条件を照合する。二元体の一般の係数から次数八の Macaulay 行列が全射の三系を選び、積の階数を検算する。次数三から六の二変数の斉次式の全ての四・五次元部分空間で補題14.3の射影を調べる。五変数の単項式の系でも補題17.1の下界を照合する。五本の証明の核の次元、第五 Chern 類と交代形式の余次元は独立に再計算し、二元体上で六行までの交代行列を全て列挙する。二次式の共通因子を固定し、それで割り切れない関係式と正則列の選択を動かし、条件の差が積の次元に現れることを確認する。三次式の等号の証明では、相対射影空間の高次順像の添字、直線上の分裂型の候補、非被約な基点を含む局所的な Rees 代数の表示を調べる。`-O` は付けない。

## 線型空間を指定した完全交叉

`python3 computations/verify_marked.py` は NumPy が必要で、`-O` を付けずに実行する。[線型空間指定稿](../papers/marked-complete-intersections.tex) §6 の配置、制限・微分の階数、切断の生成、乗法行列、Frobenius の巡回の長さと部分和、§4 の階数の表を検査する。乱数の外部入力、浮動小数点演算、数式処理系の利用はない。

## 三様体の写像類群へのモノドロミー

`python3 computations/verify_mapping.py` は標準 Python のみを使う。最適化を無効にして実行する。[中間ホモトピー稿の主定理 E](../papers/sections/homotopy_mapping.tex) の格子で三次小行列式の最大公約数を用いる。式が一から六個、次数が二から十三の多重次数18,563通りと次数二から337までの超曲面を調べる。例の表、整数の持上げの変更、十二項・四項・七項の関係と可換化で使う関係を検算する。

## 奇数次元完全交叉の中間ホモトピー群

`python3 computations/verify_homotopy.py` は標準 Python のみを使う。[中間ホモトピー稿](../papers/complete-intersection-monodromy.tex) の節点数と中間 Betti 数の二通りの式、下界、持上げの交換子と二つの二次式の偶数部分集合を検算する。後半は七型の相対ホモロジーの核の階数、縮小例の格子の指数、法二の二次形式の軌道の大きさを調べる。

## 線型空間の外積

`python3 computations/verify_cycles.py` は SymPy と同じディレクトリの `verify_sevenfold.py`、`verify_fano_monodromy.py` を使う。[外積稿](../papers/cubic-cycles.tex) の六型の個数、余階数二の具体例での交代和、分割に対応する射影の縮小例を検算する。

## 三次七様体の圏

`python3 computations/verify_sevenfold.py` は SymPy と同じディレクトリの `verify_fano_monodromy.py` を使用する。[三次七様体稿](../papers/cubic-sevenfold.tex) の Koszul ホモロジー、二十次の交点計算、接行列の核・余核と非線型項を検算する。法1009では最大階数だけを用いて有理数上の非消滅を確認する。後半では Cartan 束の Hilbert 多項式、整行列と階数一の作用の積、重み付きの三つの評価と語の成長率の下界を調べる。さらに Grothendieck 群での導来引戻しの恒等式、内部シフトと平行移動の行列、根格子の指数を検算する。完全関手の類は八次の行列で積と交換子を確認する。対角係数の偶奇条件と構造層の外積和の係数も調べる。

## 有限な Fano 問題

`python3 computations/verify_fano_monodromy.py` は標準 Python のみを使う。[独立稿](../papers/fano-monodromy.tex) の次元差を小さい型で調べ、三次七様体を含む八つの型で、Grassmann 多様体上の係数表示と二通りの固定点和を比較する。各交点計算の最終列は分岐点の因子の押出しである。標数二の被約な分岐因子の次数はその半分になる。最後に主定理 C の七型で標数2・101の接行列の余階数、核を張る行列の階数、余核に残る二次の項を確認する。

## 複数の対称行列式による平滑化

`python3 computations/verify_multiple_veronese.py` は SymPy と標準 Python を使う。[主稿 §30](../papers/sections/multiple_veronese_smoothing.tex) の表示により七・八・九・十二・十三・十八変数の純冪型で一次元の座標に対応する双線型形式の階数、二組の混合例で有理数上の二次・三次関係と変形方向を調べる。[検算例の式と数表](../notes/multiple-veronese.md)。

[verify_multiple_marking.py](verify_multiple_marking.py) も同じ依存で動く。上の検算の基底と有理数上の行基本変形を再利用する。二組を含む十三変数で偶な関係から奇な偏微分を復元し、十二変数で Hessian の対称化条件と行列式による法線座標の変換を調べる。

`python3 computations/verify_multiple_marking.py`

## 平面二重被覆の判別式14の実現

[主稿 §30.13](../papers/sections/double_plane_cubic.tex) の二つの有限計算。ともに C++17 の標準ライブラリだけを用いる。外部の表・データ・乱数を必要としない。

```bash
python3 computations/verify_double_plane_source.py
g++ -std=c++17 -Wall -Wextra -pedantic -O3 computations/verify_double_plane_lattice.cpp -o /tmp/verify_double_plane_lattice
/tmp/verify_double_plane_lattice
g++ -std=c++17 -Wall -Wextra -pedantic -O3 computations/verify_double_plane_grid.cpp -o /tmp/verify_double_plane_grid
/tmp/verify_double_plane_grid
```

[原論文の入力との照合](verify_double_plane_source.py)は標準 Python で動く。楕円曲面の切断と六つの特異ファイバーの交点から行列を組み、主稿の表と C++ の行列に照合する。指定した次数・交点数と、平方長18だけでは不十分な例も検査する。

[格子](verify_double_plane_lattice.cpp) は Gram 行列と逆行列の四倍を照合し、分母を払った平方完成で双対格子の類の表を生成する。六十四点の近傍を三組同時に指定した4,096対全てで平方長18の証人を検査する。一次の条件が同じ候補を途中で省くため、平方長18の適合ベクトル総数を返す計算ではない。

[組合せ](verify_double_plane_grid.cpp) は各集合が零を含むように平行移動した後、第一の集合だけを文字と座標の置換で割る。二集合から残る点集合の和の補集合の最大値、第三の集合で残る点の最小値を調べる。原稿でこの結果から三組を同時に避けるための不等式を得る。[幾何と有限表の対応](../notes/diagonal-cubics.md)。

## Veronese 部分環の多項式構造

```sh
python3 computations/verify_cubic_veronese.py
python3 computations/verify_torelli_bar.py
python3 computations/verify_torelli_weights.py
python3 computations/verify_torelli_quartic_weights.py
python3 computations/verify_torelli_higher_weights.py
python3 computations/verify_torelli_spectrum.py
python3 computations/verify_torelli_weights_nine.py
python3 computations/verify_torelli_two_lines.py
python3 computations/verify_torelli_five_variables.py
python3 computations/verify_torelli_parameters.py
python3 computations/verify_torelli_residues.py
python3 computations/verify_torelli_lattice.py
python3 computations/verify_torelli_rank_one.py
python3 computations/verify_torelli_incidence.py
python3 computations/verify_torelli_lifting.py
python3 computations/verify_torelli_socle.py
mkdir -p build
g++ -std=c++17 -Wall -Wextra -pedantic -O3 computations/verify_torelli_socle_direct.cpp -o build/ct-socle
build/ct-socle
python3 computations/verify_torelli_support.py
g++ -std=c++17 -Wall -Wextra -pedantic -O3 computations/verify_torelli_support_direct.cpp -o build/ct-support
build/ct-support
```

[超曲面 Torelli 稿](../papers/cubic-torelli.tex) の [二側係数の検算](verify_torelli_bar.py)は、Fermat 型の $HH_2(B,A)$ の内部次数 $N+2$ を正規化 bar 境界の疎行列から法1009で計算する。標準 Python のみ。$N=7,8,9$ を比較する。[判別式の検査](verify_torelli_rank_one.py)では三元体上で三変数の三次式の双対射影空間を列挙し、階数一条件のファイバーを線型方程式から求める。六・七変数では対角判別式の像上の二次式を単項式で検査する。

[部分空間の制限と重み](verify_torelli_weights.py) は標準 Python で [§6 後半](../notes/torelli-weights.md) の三元集合から六元集合への増大と、積の重みを検算する。十二～十四変数で直接数える方法と一点を区別した再帰を比較し、十二～百五十変数で不等式と多項式の展開を確認する。一般の変数数での証明は本文の凹な折れ線による。

[四次の重みと単項式の積](verify_torelli_quartic_weights.py) は標準 Python で、八～十一変数の四次単項式の全ての積、八次から先頭の四次因子を取り出す方法、指数を一つずつ処理する再帰の三つを照合する。二つの射影に必要な下界と重みの条件を確認し、九～二百変数で折れ線による証明の三つの有理式を検算する。

[五次三様体の検算](verify_torelli_five_variables.py) は標準 Python で [定理6.24](../papers/sections/torelli_five_variables.tex)の十次での倍元を全ての積と先頭因子で別々に数える。九次の指数ごとの四次因子の数と、二つの四次の指数を一つの九次の指数で比較する条件を調べる。

[二本の一次式](verify_torelli_two_lines.py) は Python 3.10 以上の標準ライブラリで [定理12.14–17と例12.18](../notes/torelli-bilinear.md)を検算する。整数での行列式、七頂点七辺以下の全グラフ、法101での二本の一次式による積と六例の対称性を扱う。次のスクリプトの疎行列演算を使う。

[九変数の重み](verify_torelli_weights_nine.py) は Python 3.10 以上の標準ライブラリで [§12 後半](../notes/torelli-spectrum.md)を検算する。法101で二次・三次・六次を疎行列で計算し、重み零の変数が一～四個の四例で導分と零化空間を調べる。平方の系では八個の正の重みを1～8とし、補集合の二元集合の重複度が足りない三元集合を順次除く。

[包含行列と三次七様体](verify_torelli_spectrum.py) は標準 Python で [§6 末尾](../notes/torelli-spectrum.md)の階数評価を点検する。七～十二変数で包含行列の Gram 行列、七～百五十変数で下界の定数を確認し、九変数で乗法の全成分と、非可換多項式で表した二つの次数から一次への等式を検算する。

[五次以上の二つの不等式](verify_torelli_higher_weights.py) は標準 Python で [補題6.17](../papers/sections/torelli_higher_weights.tex) の46組を全ての階数で調べ、単項式を第一指数で分ける再帰と、最後に選ぶ単項式から最後の倍元を決める方法で照合する。二つの比の多項式と八点の評価も確認する。広い範囲では二項係数による本文の不等式で証明する。

[数値不変量の検算](verify_torelli_parameters.py)は標準 Python の整数と有理数で [補題19.2](../papers/sections/torelli_unmarked.tex)の $c<3$ での全ての候補を調べる。次数・変数数がともに32以下では位相的 $K$ 群の総階数を三通りで求める。100以下では単調性と真の約数の不等式を点検する。

[整格子の検算](verify_torelli_lattice.py)は標準 Python の整数と有理数を使う。[独立稿 §16](../papers/sections/torelli_lattice.tex)の Euler 形式を、射影空間への押出し・級数展開と、剰余体の自由分解の二つから検算する。分母を払った行列式、左変異、Serre 作用も確認する。[§18](../papers/sections/torelli_isometries.tex)の無限位数の写像は三種類の式を成分で作り、恒等との差の三乗と Euler 行列との積を計算する。

[剰余次数の検算](verify_torelli_residues.py)は標準 Python で動く。[独立稿 §12](../papers/sections/torelli_residues.tex)の証明は計算に依存しない。純冪の完全交叉で、最低次数から次への乗法の全ての行列成分の一致と消滅を課し、残る自由な成分の集合を単項式の乗法と照合する。頂次数が不足する五変数の例、二つの双対から出る剰余類、一つしか乗法がない例も調べる。半分の次数の全小行列式の一次の変化は法101と法1009で検算する。

[入射対応のスキーム構造](verify_torelli_incidence.py)は SymPy を使う。二変数、$4\le d\le9$ で二種類の線型系を取り、§4 と §7 で使う次数の分配について、積の関係から階数一条件を作り、単元の係数を持つ変数の消去と有理数上の Gröbner 基底で、被約化を取らずに方程式を照合する。比較定理の不等式は $3\le d\le80$、$2\le m\le9$ の範囲でも検算する。

[同型の持上げの検算](verify_torelli_lifting.py)は標準 Python で実行する。純冪での微分の全列と余核の基底を別々に列挙する。$3\le d\le100$ では適用範囲の最小変数数から20個多い値まで、階数増加の上界と二つの冪の積に対する不等式を有理数上で確かめる。純冪と三角形の関係で完全旗からの頂次数への積を作り、$N\le8,\ 1\le b\le4$ で基本因子の指数が $-3$ から3のとき全ての中間次数を調べる。[一般点での評価](../papers/sections/torelli_lifting.tex)と[分離性の証明](../papers/sections/torelli_separation.tex)は独立稿 §6。

[独立稿 §7](../papers/sections/torelli_short_products.tex) の式 (7.3) には標準 [Python](verify_torelli_socle.py) と [C++17](verify_torelli_socle_direct.cpp) の二実装がある。表の五つの入力に対して同じ係数を作る。前者は指数列を $2b$ 進数に詰めて単項式を掛け、二元体の列消去と余核への写像を計算する。後者は有界な指数列を全走査し、成分ごとに足した指数から行を作る。転置した行列を消去し、$b=2$ では行の関係を三次単項式で縮約した双対写像を使う。標数零に戻すときは最大階数と余核の次元を使う。[§10](../papers/sections/torelli_quintic.tex) の式 (10.2) では十、十一、十二変数について七次と八次で同様の計算を行い、七次の元に一次式を掛けた写像を八次の余核とその双対から調べる。

[独立稿 §8](../papers/sections/torelli_cubic_support.tex) の式 (8.7) は標準 [Python](verify_torelli_support.py) と [C++17](verify_torelli_support_direct.cpp) で法七の階数を求める。十六変数、パラメータに現れる添字の個数が1から4までの四つの行列について、列を追加する前後を比較する。前者は入力に二次式を掛け、法七の三ビットを桁ごとにまとめて列を消去する。後者は各出力から添字の対を抜き、整数の剰余で行消去する。正標数での階数と標数零での上界が一致することと、多変数の場合への移行を本文で確認する。

[独立稿 §9](../papers/sections/torelli_filtered.tex) の式 (9.4) と [§10](../papers/sections/torelli_quintic.tex) の式 (10.1) は、同じ法七での[列消去](verify_torelli_filtered.cpp)と[行消去](verify_torelli_filtered_rows.cpp)を使う。出力の先頭四列は変数数、二重次数と添字集合の大きさ。後の四列は一次・二次の微分の階数、乗法の始域の一次の微分の階数、乗法での階数の増分で、乗法を使わない場合は末尾二列に零を入れる。九変数の共通部分では単射性に使う二列だけを計算し、他にハイフンを置く。いずれも C++17 で assert を有効にする。

```sh
mkdir -p build
g++ -std=c++17 -O3 -march=native computations/verify_torelli_filtered.cpp -o build/filtered
g++ -std=c++17 -O3 -march=native computations/verify_torelli_filtered_rows.cpp -o build/filtered-rows
build/filtered > build/filtered-cols.txt
build/filtered-rows > build/filtered-rows.txt
diff -u build/filtered-cols.txt build/filtered-rows.txt
```

`python3 computations/verify_torelli_bilinear.py` は標準 Python で動く。[双線型関係](../notes/torelli-bilinear.md)の十二～十四変数で、部分集合を一元ずつ分けて求める下界と二進順で達する値を照合する。二つの一次式で割った後の階数、純粋な平方の系の置換に対する双線型関係の核も計算する。一般の系における階数二の関係の存在判定は含めない。

[独立稿 §11](../papers/sections/torelli_cubic_low.tex) の法61での二つの検算は次の通り。C++17 で assert を有効にする。三次式による消去は最大で約4 GiB のメモリを必要とし、他の表に比べて時間がかかる。通常の整数演算と、対応する環境での AVX512 VNNI による整数演算の両方を [共通の行消去](verify_torelli_cubic_matrix.hpp) に置く。後者を無効にするには `-DTOR_PORTABLE` を指定する。

```sh
mkdir -p build
for n in 15 16
do
    g++ -std=c++17 -O3 -march=native -DNV=$n computations/verify_torelli_cubic_local.cpp -o build/ct-local-$n
    build/ct-local-$n
    g++ -std=c++17 -O3 -march=native -DNV=$n computations/verify_torelli_cubic_global.cpp -o build/ct-global-$n
    build/ct-global-$n > build/ct-global-$n.txt
done
python3 computations/verify_torelli_cubic_orbits.py build/ct-global-15.txt build/ct-global-16.txt
```

[三次式による消去](verify_torelli_cubic_global.cpp) は引数 $k$ を渡せばその平行移動の指標の代表だけを扱う。十五変数では $k=0,1,3,5$、十六変数では $k=0,1$。Euler 関係と二つ目の微分を合わせた像は、固定した線型写像との合成で必要な階数の下界を確認する。零次の余核の双対基底を消去前の全ての生成関係に代入し、乗法で引き戻してその階数を取る。第一の微分の行列は像を行に並べる。[指標の検算](verify_torelli_cubic_orbits.py) は標準 Python のみ。引数なしなら各項の指標と交代和だけを計算する。引数があれば各指標ごとに出力と比較する。これだけでは微分と積の階数は検証できない。

[小さい添字集合の検算](verify_torelli_cubic_local.cpp) は各集合での微分、$R_{1,5}$ からの単射、$R_{2,4}$ からの単射と対称性を計算する。対称性については $r=2$ の制限と $r=3,4$ の次数付きの違いに注意する。

[主稿 §§30.15–17](../papers/sections/cubic_veronese_recovery.tex) の [接空間の検算](verify_cubic_veronese.py)。標準 Python で、二つの単項式の積を並べ替えて得る全ての関係を微分し、法1009の疎行列の消去で接空間と部分環の次数零の導分の次元を別々に求める。適用外の六変数、七・九変数の Fermat 型と三変数ごとに Hesse 型を入れた二次完全交叉、五変数の Fermat 四次を含む。法1009での階数が標数零での階数の下界を与える。

## Euler 数と符号型での変形連結性

[主稿 §30.19](../papers/sections/sign_twenty_one.tex) の二十一変数、階数八の部分の検算は次で再現できる。[Python 版](verify_sign_twenty_one.py)は NumPy の整数積で二重変換を使い、[C++17 版](verify_sign_twenty_one_direct.cpp)は元の符号で重みを直接足す。二重変換を使わずに交代形式を検査できる。両方で候補数と上界を比較する。

```sh
python3 computations/verify_sign_twenty_one.py
mkdir -p build
g++ -std=c++17 -O3 computations/verify_sign_twenty_one_direct.cpp -o build/sign-twenty-one-direct
build/sign-twenty-one-direct
```

[部分群と共通固定部分の照合](verify_diagonal_euler.py)は標準 Python で動く。下の判定器と同じ JSON の整数行列と分母を使う。入力がなければ五変数の全符号行列、合成数を含む他の分母の例で二つの有理式を比較し、階数六・八での上界と合同式を有理数で確認する。入力があると、空集合を含む部分集合の和を計算する。オプション `--pairs` は全群元の対を列挙するため小さい群用。proper 性を仮定して初めて計算値を Euler 数と解釈できる。

```bash
python3 computations/verify_diagonal_euler.py
python3 computations/verify_diagonal_euler.py --input case.json --pairs
```

[連結な一成分](../papers/sections/all_diagonal_graph.tex)の [検算](verify_diagonal_graph.py) は四～八頂点のグラフの型を判定し、四・五頂点の重複度を三次対称冪の指標公式で調べる。三百変数以下では二重辺を持つ星の不等式を検査する。標準 Python を使う。

```sh
python3 computations/verify_diagonal_graph.py
```

[三辺の六端点](../papers/sections/all_diagonal_three_edges.tex)の [計算](verify_diagonal_three_edges.py) は定理30.80の有限和を二通りに実行する。六点の番号を区別した計算と同型でまとめた計算で最小値を照合する。[二座標の上界](../papers/sections/all_diagonal_pair.tex)の [検算](verify_diagonal_pair.py) は小さい台での集合の対の最大個数、奇数長巡回での等式、辺と成分の重複度を調べる。ともに標準 Python で実行できる。

```sh
python3 computations/verify_diagonal_three_edges.py
python3 computations/verify_diagonal_pair.py
```

[反転のグラフ](../papers/sections/all_diagonal_matching.tex)の [検算](verify_diagonal_matching.py) は標準 Python で実行できる。六頂点までの単純グラフと四頂点の多重グラフで、三次単項式の重み、完全マッチング、切断の大きさからの復元を調べる。同符号の辺を含む場合と、二つの部分的な全単射を比較する場合の有限検算を含む。

```sh
python3 computations/verify_diagonal_matching.py
```

[二準素部分の作用](../papers/sections/all_diagonal_effective.tex)の [検算](verify_diagonal_effective.py) は標準 Python で、移動座標の外での二項の条件と、両立する最大個数を別々に計算する。可換側では十五・十八変数、二元体上の階数一～三で跡が非負の重複度を全て列挙し、三次式から自己準同型を引いた結果を下界と比べる。

```bash
python3 computations/verify_diagonal_effective.py
```

[三と互いに素な位数](../papers/sections/all_diagonal_coprime.tex)の検算は [verify_diagonal_coprime.py](verify_diagonal_coprime.py) を使う。標準 Python で動く。円分多項式で文字和を直接簡約した結果と、同じ巡回群ごとにまとめた部分群の式を比較する。非零の全ての文字で最小付値の選択を確認し、最高位の符号の重複度と二次の階数差も検査する。群の式の検査には幾何学的実現を仮定しない。

```bash
python3 computations/verify_diagonal_coprime.py
```

[双対群の交代跡](verify_sign_character.py) は [主稿 §30.14](../papers/sections/sign_character.tex) の恒等式の検算。標準 Python で、奇数次数の頂点がある場合の Fourier 係数の符号、偶数次数の場合の二つの和、各座標の下界と法九での合同式を確認する。グラフの標識を残す。引数なしで七頂点まで（奇数次数は六頂点まで）、短い検査は次の通り。

```bash
python3 computations/verify_sign_character.py --max-n 6
```

[符号の有限表](verify_sign_euler.cpp)は C++17 の標準ライブラリのみを使う。孤立頂点を除いた三～十一頂点の全ての偶数次数グラフについて、同型なものの重複を許す列挙と整数の部分集合和を実行する。完成数3,249,086、主小行列の階数との照合4,655件。[証明](../papers/sections/sign_euler.tex)ではこの表のほかに、階数の小さい場合の上界と階数八の別の議論が必要である。

```bash
g++ -std=c++17 -O3 -Wall -Wextra -pedantic computations/verify_sign_euler.cpp -o /tmp/verify_sign_euler
/tmp/verify_sign_euler
```

## 九変数の一般の対角係数

[verify_diagonal_nine.py](verify_diagonal_nine.py) は NumPy を用いる。三乗根だけの交換行列は [三乗根交換稿](../papers/diagonal-cubics.tex) 主定理 C で処理する。それ以外の [有限表](../papers/sections/all_diagonal_nine.tex) の全8,727件を検査する。次のオプションで群元の列挙との照合も全件で行う。

```bash
python3 computations/verify_diagonal_nine.py --all-sectors
```

三乗根型に対する商の置換の復元は、恒等行列と交換行列の和・差の二行の差をスカラー行を法として比較し、得た巡回から元の行列とのずれを全成分で照合する。九変数で符号成分があるときは、三成分で符号の一頂点の列を零にしてから下の判定を使う。詳しくは [監査ノート](../notes/diagonal-cubics.md) を参照。

## 十二変数の一般の対角係数

[主稿 §30.23](../papers/sections/all_diagonal_twelve.tex) のうち、奇数位数および符号三角形の定理で決まる場合を除いた有限表。標準 Python と C++17 で実行する。

```bash
mkdir -p build
python3 computations/verify_diagonal_twelve.py >build/twelve-input.txt
g++ -O3 -std=c++17 -Wall -Wextra computations/verify_diagonal_twelve.cpp -o build/twelve-count
build/twelve-count --audit <build/twelve-input.txt
```

最初に二準素部分の行列と三成分のラベルの分割を求め、標準エラー出力に各段階の件数を出す。次に三成分の交代形式を全て取り、9,682項から作る整数値の和を三点の Fourier 変換で求める。`--audit` は共通の関数表を上三角の二分によっても評価し、全14,800,040件で突き合わせる。符号行列だけなら別の母関数でも確認する。適切な圏の同型類の数を求める計算ではない。下の `verify_diagonal_triangles.py` でも二つの三角形、五頂点の完全グラフとその変更、位数四の例で判定器と留数を照合する。

## 符号三角形と奇数成分

`python3 computations/verify_diagonal_triangles.py` は標準 Python と下の判定器を使う。[主稿 §30.21](../papers/sections/all_diagonal_triangles.tex) に対応し、二成分を消す前後で偏微分の関係を引いた留数を数える。六～十八変数、符号頂点の三成分が相異なる場合、位数十、三変数の積がもとの表示で中心に入らず一列の変更で入る場合を含む。九変数の81件は重みを標識して数え、二つのアフィン直線が一致する場合を含める。

`python3 computations/verify_diagonal_mixed.py` は同じ環境で動く。[主稿 §30.22](../papers/sections/all_diagonal_mixed.tex) の三つの対の指標を、Jacobian 環の分数式、非負の表、24個の基底の内積で照合する。四座標の交代行列と平行移動、六個の単独の添字を使った例外項の組を列挙する。七～十八変数で中心に移せない一～三個の三角形の例について、係数行列からの留数と奇数成分の重みごとの積を照合する。位数18の例と分母の変更も含む。

## 奇数位数の交換係数

`python3 computations/verify_diagonal_odd.py` は標準 Python と下の判定器を使う。[主稿 §30.20](../papers/sections/all_diagonal_odd.tex) の固定空間の公式を、$(\mathbb Z/q)^2$ の標準交代対合で $q=5,7,9,11,15$ として検算する。一方は群元と三乗根を固定し偏微分の関係を引く。他方は移動座標と平方因子を含まない単項式を選ぶ。三捩れ以外の台が三点・四点の両方が現れること、分母の倍数で入力しても判定が変わらないことも検査する。

## 任意の対角係数での二次関係の判定

[判定器](verify_diagonal_rotation.py)は標準 Python で動く。入力なしで五変数の三乗根型と七変数の[有限表](../papers/sections/all_diagonal_low.tex)、高次元の行列例を検査する。JSON を与えると[定理29.2・29.3](../papers/sections/all_diagonal_rotation.tex)と[定理30.86・系30.90](../papers/sections/all_diagonal_graph.tex)の表示からの判定を実行する。整数行列 $E$、正の整数 $M$ に対して $q_{ij}=\exp(2\pi\sqrt{-1}\,E_{ij}/M)$ とする。

```bash
python3 computations/verify_diagonal_rotation.py
python3 computations/verify_diagonal_rotation.py --input case.json
```

`case.json` の例。添字は0始まり。交換行列と異なる三添字の積の支持を与える。

```json
{
  "numerator": [
    [0,1,1,0,0,0,0],
    [1,0,1,0,0,0,0],
    [1,1,0,0,0,0,0],
    [0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0]
  ],
  "denominator": 2,
  "marked": false,
  "triples": [[0,1,2]]
}
```

`marked` が true なら回転を保つ同値、false なら回転を指定しない同値を判定する。後者は六変数を除く全ての $N\ge5$ で全係数に適用できる。行列条件が成立すれば `shift_numerator` と `shift_denominator` の商が $s_0=0$ とした列 $s$ を与える。変更後の成分は $C_{ij}+s_j-s_i$ である。六変数では二成分が非零の場合、三乗根以外を含む場合、最上次数の条件を満たさない場合にも使える。`deformation_connected_if_proper` は判定できる範囲で変形連結性を示す。実現を否定しただけでは変形非連結は従わず、この欄が `null` の場合もある。六変数の符号型で三角形の積が消える場合のみ、無標識では `realizable_if_proper` が true で `special_cubic_discriminant` が14、回転付きでは `realizable_if_proper` が false となる。一般に `null` や範囲外の例外は未判定を表す。上の例では `realizable_if_proper` は true で、`triples` を空にすれば false。非零中心三次式、全 coherent 圏の proper 性は別途確認する。一部の支持の矛盾は命題29.7で検出する。係数の滑らかさ、実際の核や三次式の同型類を計算する機能は含めない。

九変数で同じ符号三角形の積の有無を調べる例。ここでは分母を二にして、最初の三座標だけを反交換させる。対応する被覆には $\sum_{i=1}^3(x_i^2 u_i+u_i^3+w_i^3)+a x_1x_2x_3$ で $a=0$ と一般の非零の $a$ を使える。

```bash
python3 - <<'PY'
import sys
sys.path.insert(0, 'computations')
from verify_diagonal_rotation import criterion
c = [[int(i != j and max(i, j) < 3) for j in range(9)] for i in range(9)]
for products in ([], [[0, 1, 2]]):
    print(criterion(c, 2, False, products))
PY
```

両方で行列条件は真であり、可換実現は順に偽、真となる。

## 一般の対角係数の五様体

[verify_diagonal_low.py](verify_diagonal_low.py) は標準 Python だけを用いる。[主稿の有限表](../papers/sections/all_diagonal_low.tex)の全19,044件を各175項で検査する。通常は各値の最初の例、101件ごとおよび20以上の全例を群元からも計算する。次の指定は全件を二通りで検査する。

```bash
python3 computations/verify_diagonal_low.py --all-sectors
```

## 三次四様体の実現数

`python3 computations/verify_cubic_partners.py` で [標識付き質量](cubic_marked_mass.py)の検算を行う。SymPy を使う。[定理3.1](../papers/sections/partners_mass.tex) の二進と三進の局所式、根格子の質量、階数二の簡約形式の全列挙と [根の補正](../papers/sections/partners_roots.tex) を照合する。入力の例は [検算](verify_cubic_partners.py) の check_binary と check_boundary にある。weighted_bounds の上下界は自己同型群の位数の逆数で重みを付けた個数に超越 Hodge 等長群の位数を掛けた量に対するものである。指標の導手、二・三進の長さが小さい例を想定する。[点検箇所](../notes/cubic-partners.md)。

`python3 computations/verify_cubic_unitary.py` は [定理6.1](../papers/sections/partners_unitary.tex) の特殊値と有限体上の解、[定理9.1](../papers/sections/partners_twenty.tex) の II で三と互いに素な場合の二重剰余を照合する。SymPy と上記の標識付き質量の計算を使う。関数 unitary_mass は行列式と Eisenstein 整数環上の各素点での最小生成元数を受け取り、符号など定理の入力条件を仮定する。

`python3 computations/verify_cubic_twenty.py` は SymPy を使用し、[補題7.1](../papers/sections/partners_symmetry.tex) の重複度と [定理9.1](../papers/sections/partners_twenty.tex) の二型を調べる。三の部分を分離せず判別群上で直交補を鏡映により移し、二重剰余の軌道と安定群を数える。[主定理 F と定理10.2](../papers/sections/partners_twists.tex) について、限られた範囲で原始等方元の可除性を直接列挙し、捩れのない K3 曲面の表示数は別の二重剰余で検算する。

`python3 computations/verify_cubic_flags.py` は SymPy で整数を素因数分解し、[主定理 G の積公式](../papers/sections/partners_flag_products.tex) と [定理11.1](../papers/sections/partners_flags.tex) の等方元を二回選ぶ方法を比べる。後者は素数ごとに分けず、判別群全体で上格子、二本の半直線の交換、Hodge 等長群による軌道を直接計算する。

`python3 computations/verify_cubic_bounds.py` は [主定理 H の証明](../papers/sections/partners_bounds.tex) の検算。標準 Python で二進の二種類の偶平面と巡回群を含む有限二次形式の値を直接列挙し、位数を制限して補題13.3の上界と比較する。下界の系列では階数二の部分格子の Gauss 簡約、有限体上の平方和、階数二十一の合同式を確認する。

`python3 computations/verify_cubic_divisors.py` は [Hassett 因子](../papers/sections/partners_divisors.tex)・[捩れ K3 曲面の成分](../papers/sections/partners_cover.tex) の検算。標準 Python で判別群の生成元の像から等長群を列挙し、三点の置換、二つの安定群、核から得られる各位数の表示数と標識を忘れる次数を計算する。

`python3 computations/verify_cubic_density.py` は [同時実現](../papers/sections/partners_density.tex) の補助格子と鏡映の検算。標準 Python で逆行列から判別群の基底を取り、二つの四次元格子からの $E_8$ の構成を検査する。低階数の例では中国剰余定理でベクトルを選び、通常とエルミートの両方の鏡映による像について、内積と二次の小行列式の最大公約数を求める。

`python3 computations/verify_cubic_limits.py` は [極限測度の重み](../papers/sections/partners_limits.tex) の検算。標準 Python で法三の二本のベクトルについて Gram 行列と非退化部分への射影の核を順に集計し、根基に入る一次結合には法九の条件を加える。三進密度の比から系19.4の重みを確認する。

`python3 computations/verify_cubic_orders.py` は [曲面上の位数](../papers/sections/partners_orders.tex) と [局所条件](../papers/sections/partners_congruences.tex) の検算。標準 Python で $A_2(k)$ の双対格子に入る条件と等方性を全剰余対から復元し、三元格子で Gram 行列の誤差を法の精度を上げながら補正する。階数十九の反例で二つの必要条件を法五で照合する。

`python3 computations/verify_cubic_ball.py` は [回転と標識](../papers/sections/partners_denominators.tex) と [球の周期での同時実現](../papers/sections/partners_ball_glue.tex) の検算。標準 Python で三の倍数でない法ごとに二次形式を保つ行列を全て作り、回転とその逆を使ったときの分母を計算する。惰性素数では位数三の作用を保つ対称形式の行列式を調べる。

`python3 computations/verify_cubic_denominators.py` は [有理作用の交代対](../papers/sections/partners_rational.tex) と [二つの延長の分母](../papers/sections/partners_splitting.tex) の検算。三進の二つの平方類で有限二次形式の等長埋込みを列挙し、作用の差の像の位数と指数、交代対の値の位数、行列式の式を照合する。自己同型群の重みを外した分布も有理数で求める。Python 3.10 以上の標準ライブラリのみ。

`python3 computations/verify_cubic_neighbors.py` は [最小指数](../papers/sections/partners_nearest.tex)・[モノドロミー](../papers/sections/partners_lagrange.tex)・[逆向きの次数](../papers/sections/partners_neighbors.tex) の検算。有限交代群のシンプレクティック基底の数を直交補に移しながら計算し、全ての Lagrange 部分群を列挙して基本行列による固定点と [合同の段階](../papers/sections/partners_tiers.tex) を調べる。素数指数では各平面の二次形式の値の分布を合成し、等方直線の数から得る次数と体積比を比較する。Python 3.10 以上の標準ライブラリのみ。

`python3 computations/verify_cubic_monodromy.py` は [逆向きのモノドロミー](../papers/sections/partners_reverse.tex)・[不分岐](../papers/sections/partners_unramified.tex) と [三進](../papers/sections/partners_ramified.tex) の核の検算。整数環を素数の平方で還元し、二本のベクトルの組を等長変換で動かす。跡零の歪随伴行列に関する内積の条件を作り、単元と素数の一倍の付値のピボットを数える。三進のより小さい階数で、法三の全行列とその置換も列挙する。Python 3.10 以上の標準ライブラリのみ。

## 三乗根交換型の可換実現

`python3 computations/verify_diagonal_family.py` は SymPy を用いる。[独立稿 §§12–14](../papers/sections/diagonal_family.tex) の四つの体積下界、Pham の生成元と Mukai 格子の貼り合わせ、各巡回部分群の不変格子と双対の交わりを調べる。四つの群の区別に三進判別形式を使う。[検算の範囲](../notes/diagonal-family.md)。

[判別式243の検算](verify_diagonal_partners.py)は `python3 computations/verify_diagonal_partners.py` で実行する。標準 Python で [独立稿 §§10–11](../papers/sections/diagonal_partners.tex) の定重み符号、符号付き置換と回転の作用、判別形式の等長群の商、被覆群の個数を調べる。

`python3 computations/verify_diagonal_permutation.py` で [三乗根交換稿](../papers/diagonal-cubics.tex) §§2–3 の式を検算する。NumPy を用いて規格化した五変数の729行列、七変数の14,348,907行列の各寄与を数え、最大値を取る行列の集合を奇数長の巡回のみを持つ置換と比較する。固定レベルから独立にも五変数の全行列と七変数の130行列を調べる。計算法と数表は [監査](../notes/diagonal-cubics.md) にある。

[verify_diagonal_quotient.py](verify_diagonal_quotient.py) は三乗根交換稿 §§7–8 の検算。六変数の規格化した729行列で二次数の次元、符号と巡回型、負符号の許容単項式を調べる。九・十二・十五変数ではそれぞれ50例。前節のスクリプトを読み込む。

[verify_diagonal_k3.py](verify_diagonal_k3.py) は同稿 §§8–9 の検算。負符号の234作用から位数81の群へ移す936回の転置、二つの判別形式、偏極の数値例と階数20の Fourier 変換に使う多項式を調べる。

```
python3 computations/verify_diagonal_quotient.py
python3 computations/verify_diagonal_k3.py
```

## 行列式族

[verify_polar_degree.py](verify_polar_degree.py) は第一論文 §12 の検算。正二十面体の軸から作る二表示の偏極と係数を法31で、四面体の対称性を持つ四表示の偏極を二次体上で、滑らかさと微分の行列式を法23・19で検査する。三つ組の比35個、枠の行列式の比、安定化群を用いた下界の算術も調べる。偏極の再帰公式は下の行列式族のスクリプトを使う。

[verify_polar_pencil.py](verify_polar_pencil.py) は第一論文 §13 と [補足](../notes/polar-pencil.md) の検算。判別式と交点数の二つの式を照合し、六変数・七変数のそれぞれで階数二と三の行列に所定の勾配を与え、Hessian の非退化性を有理数上で検査する。一般のファイバー数や分岐の一意性の証明は原稿と補足にある。

[verify_polar_critical.py](verify_polar_critical.py) は第一論文 §14 の検算。標準ライブラリのみで動く。六点配置の Euler 数の積分を20固定点の有理数演算で計算する。全座標が非零の層で節点を補正する前の項を、単項式イデアルの低次の Segre 類と、九次元の錐の二通りの単体分割で比較する。分割では各錐を14不等式で与え、八つを等号にした一次方程式から全21本の半直線を得て、端から順に頂点を取る。節点の寄与の符号や臨界点の変形は原稿を参照。

[verify_fourfold_degree.py](verify_fourfold_degree.py) は第一論文 §15 の計算。標準ライブラリの有理数演算で、旗と完全二次曲線の2,880固定点について、射影束と例外因子で直接局所化した寄与を二つの留数和を取った式と照合する。別の六重みでも表の各項と一般次数24,555を再計算する。幾何学的な帰着、境界の解消と極限の正当化は原稿にある。`--hyperplanes` を加えると[七変数の超平面切断](../notes/polar-fivefold.md)で用いる追加の20,160固定点と別の七重みによる表の一致も確認する。接超平面での補正を含めた一般次数は求めていない。

[verify_polar_ideals.py](verify_polar_ideals.py) は第一論文 §16 の検算。SymPy で行列式と立方の係数を展開し、跡を消した二次・三次の恒等式、階数一と二、重み付きブローアップ後の局所表示を比較する。

[verify_fivefold_degree.py](verify_fivefold_degree.py) は第一論文 §17 の計算。標準ライブラリで二組の七重みについて各 $4M_k$ と補正前後の表を有理数で照合し、一般次数245,162,889を確かめる。カスプの規格化による局所式とも比較する。`--k 1 2 3` で初めの三項だけ、`--weights 5 21 -37 117 -631 2871 9257` で第二組だけを取れる。`--degree -1` は次数負一の係数の消滅検査。

[verify_polar_low_terms.py](verify_polar_low_terms.py) は[二次元・三次元の項の別計算](../notes/polar-flag.md)。三次元の階数三の項には次の二つの計算結果を使う。外側の対の除去に SymPy を用いる。

[verify_polar_ranks.py](verify_polar_ranks.py) は[七変数の四項の分解](../notes/polar-ranks.md)に使う計算。標準ライブラリで Aronhold の交代式の係数、長さ三以下の入射の Euler 数を二組の重みで計算し、外側の四条件を外した対照計算も行う。この分解では B₃ だけを求める。

[verify_polar_marginals.py](verify_polar_marginals.py) は[二つの条件の個別の積分](../notes/polar-localization.md)の計算。標準ライブラリで動き、旗と二次曲線の列挙には `verify_fourfold_degree.py` を使う。二組の七重みと旗の取り方による恒等式を比較する。補正前の値から七変数の一般次数を結論しない。

[verify_formal_smoothing.py](verify_formal_smoothing.py) は第一論文 §§10–11 で使う符号と法座標の規格化、平面曲線の滑らかさ、代数的な枝の反転公式と飛び飛びの指数の比較を有限範囲で検査する。判定の証明には降下、正規化と射影曲線上の因子の議論が必要である。

[verify_period_torelli.py](verify_period_torelli.py) は周期稿 §§7–9 の検算。滑らかな Fermat 三次と二種類の三様体で、接空間の行列から一次延長と評価を有理数上で解き、二次の積の一意性と三次の積の階数を調べる。二つの境界例では一次延長の一致、八つの一次関係と六つの二次式、$u^2=0$ での評価の双対の階数69、二つの独立な行列による可換条件の解が同じスカラーに限られることを確認する。下の周期稿のスクリプトから単項式の剰余計算を読み込む。

[verify_smoothing_lifts.py](verify_smoothing_lifts.py) は第一論文 §§8–9 の検算。階数一への制限・行列式軌道の階数50・34、二重積からの復元の核の次元1と2、九つの合同変換の微分を調べる。定理9.2の49次小行列式は、偏極の係数を Hessian から別に計算して整数上で求める。微分の階数は一般に33、Fermat の偏極持上げで12となる。自己同値の作用や切断の補間の証明には原稿の議論を使う。

[verify_veronese_periods.py](verify_veronese_periods.py) は [周期稿](../papers/veronese-periods.tex) のチャートの行列式、体積形式、吹上げの表示を確認する。$G=w^3+\sum_i d_{ii}^3+k w d_{11}d_{12}+c w(\operatorname{adj}D)_{11}$、$(k,c)=(0,0),(0,1),(5,0)$ の三例で、式 (4.1) を $u^2=0$、$u=0$、$u=p=0$ と順に組み合わせて有理数上の Gröbner 基底を計算する。長さ256・128・126、次数七で $w\det M$ の非消滅、231 対に対する43係数の階数34と法方向を加えた階数35、二つの消滅空間と乗法の核の一致、Fermat の二持上げの法微分の差を検査する。サイクルの輸送・周期積分の同定は原稿による。

[verify_determinant_smoothing.py](verify_determinant_smoothing.py) の `check_sectors` は、二つの Fermat 式について各固定空間上で Jacobian 単項式を数え、シフト次数 0–7、HH⁰・HH¹・HH² と各成分の内訳を検査する。Koszul 双対の基底の符号も調べる。一般の式や双加群の同定は [補題3.1](../papers/sections/determinant_sectors.tex) による。

`check_marked_tangent` は、四次項が 0 と 5v₁³v₂ の二例で、標識付き座標の変化を含む二次・三次関係の線形化を有理数上で検査する。関係の変更を含む 68 列の階数は 52、係数 43 列の追加で 86 になる。さらに mod 300 の全剰余類で線束の条件と一意性を検査する。ほかの検査は SymPy のみを使い、対称行列式の行列因子化、六つの偏微分、奇閉射の全九積、対称小行列式の関係、四次・六次の全単項式の持上げを検算する。対角例と偶符号像外の例で det M と w det M の非消滅を有理係数 Gröbner 基底で検査する。偶符号像外の例で三次式空間への接写像が t=1 で全階数になることを標数101への還元で確認する。相対対角や形式変形の証明は [主稿と監査ノート](../notes/fivefold-audit.md) による。

完全偏極の43単項式について九つの無限小変換を検査する。周期3と6は有限範囲で添字を確認する。二種類の安定化群を持つ例の滑らかさは各座標を一に規格化して検査する。標数101の計算では完全偏極に現れる分母を15倍してから還元する。判別式の重複度、相対対角の厚生成、全ての圏族に対する接触次数の必要性を有限計算だけからは結論しない。

## 環境と優先する検算

Python 3、requirements.txt（NumPy、SymPy）、必要に応じ C++17 コンパイラ。

```sh
python3 -m pip install -r requirements.txt
python3 computations/verify_determinant_smoothing.py
python3 computations/verify_veronese_periods.py
python3 computations/verify_period_torelli.py
python3 computations/verify_smoothing_lifts.py
python3 computations/verify_formal_smoothing.py
python3 computations/verify_polar_degree.py
python3 computations/verify_polar_pencil.py
python3 computations/verify_polar_critical.py
python3 computations/verify_fourfold_degree.py
python3 computations/verify_polar_ideals.py
python3 computations/verify_fivefold_degree.py
python3 computations/verify_polar_low_terms.py
python3 computations/verify_polar_ranks.py
python3 computations/verify_polar_marginals.py
python3 computations/verify_cubic_orbit_generator.py
python3 computations/verify_veronese_boundary_mutation.py
python3 computations/verify_quantum_fermat_obstruction.py
python3 computations/verify_narrow_fivefold_counterexample.py
python3 computations/verify_two_elliptic_fivefold_relations.py
python3 computations/verify_narrow_quantum_threefolds.py
python3 computations/verify_cyclic_fermat_sector_comparison.py
python3 computations/verify_diagonal_quantum_support.py
python3 computations/verify_diagonal_sign_sectors.py
python3 computations/verify_diagonal_clifford_dual.py
```

行列式三次の横断切片、重み付き拡大チャート、中心被覆と分裂 Clifford 代数、偶符号の底変更、非偶符号例の滑らかさ、横断特異点の解消の検算は `python3 computations/verify_veronese_cubic_degeneration.py` で再現する。

次数一三様体の三重積からの復元、退化因子の Smith 標準形と被覆対合の Hochschild 指標は `python3 computations/verify_fivefold_triple_kernel.py` で検算する。三様体の型 II の判別式上の四例と滑らかな対照例について、勾配の零点・通常二重点と、別の鉛筆の判別式のノルム計算は `python3 computations/verify_threefold_discriminant.py` で行う。

偶符号五様体の全環の 23 関係、重み付き六次式の偶数 Jacobian 部分、socle への乗法対、次数一 del Pezzo 比較の 64 基底積・Koszul 共役・五つの非恒等 sector、Hesse 切片と Fermat 六次式の符号部分群は `verify_narrow_fivefold_counterexample.py` で再現する。

五様体の二平面条件の 45 個の線型制約と接写像の階数 24 は `verify_two_elliptic_fivefold_relations.py` で再現する。楕円因子の Bockstein の単射性に使う有限行列は `python3 computations/verify_elliptic_bockstein.py` で検算する。

## 証明書・追加モード

```sh
mkdir -p build
python3 computations/verify_clifford_mixed_shamash_third_middle.py --certificate build/clifford_third_middle.json
python3 computations/verify_mixed_two_dimensional_ext.py --zero-example
python3 computations/verify_mixed_two_dimensional_ext.py --universal
python3 computations/verify_interfactor_pbw.py --clifford
python3 computations/verify_jacobi_rank.py --verify computations/jacobi_rank_certificate.json
python3 computations/verify_jacobi_vertex.py --verify computations/jacobi_vertex_certificate.json
python3 computations/verify_jacobi_rank.py --generate build/jacobi_rank_certificate.json
python3 computations/verify_jacobi_rank.py --verify build/jacobi_rank_certificate.json
```

二次行列の生成と保存済み小行列の検証は別のコード経路を使い、法32003で非零の整数行列式を用いる。八次元頂点の次数三縮約写像の検証は法2での整数行列の階数下界を標数零へ移すもので、標数二の三次多項式の幾何を主張しない。過去の記録では約450 MBの出力・約220 MBのメモリを要した（環境依存）。生成物は `build/` に置き追跡しない。その他の追加モード（`--export` 等）は各スクリプトの引数を確認する。

通常の混合第五の検算は保存した [harmonic_linear_products.json](data/harmonic_linear_products.json) の必要な73項を使う。原データからの抽出・規約の再検証は同 JSON の出典・SHA-256 を参照し、`star5.txt`、`kontsevich_2_k.txt`、`weights_kontsevich_2_k.txt`（k=1,…,5）を用意して、`python3 computations/verify_mixed_fifth.py --source-directory build/harmonic-source` を実行する。全73項について star5 の係数/2^k=raw weight/|Aut| を照合する。外部の全データを Git に追加しない。

補助ノートの組版：`latexmk -lualatex -outdir=build/notes notes/relative_construction_obstacles.tex`、`latexmk -lualatex -outdir=build/notes notes/central_cubic_generic_smoothness.tex`。七稿の相互参照込み組版は `python3 scripts/build_papers.py`。量子化の再現は [別 repo の再現入口](https://github.com/uedakazushi/cubic-quantization/blob/main/computations/quantization/README.md) を参照する。

## 計算資産索引

以下は現行ソース一覧であり、一括再実行済みのリストではない。通常は `python3 computations/ファイル名.py`、追加モードは各コード・検証範囲を参照する。

### 反例・対角量子三様体

- [verify_cyclic_fermat_sector_comparison.py](verify_cyclic_fermat_sector_comparison.py)
- [verify_diagonal_clifford_dual.py](verify_diagonal_clifford_dual.py)
- [verify_diagonal_quantum_support.py](verify_diagonal_quantum_support.py)
- [verify_diagonal_sign_sectors.py](verify_diagonal_sign_sectors.py)
- [verify_narrow_fivefold_counterexample.py](verify_narrow_fivefold_counterexample.py)
- [verify_narrow_quantum_threefolds.py](verify_narrow_quantum_threefolds.py) は三乗根型の分類に加え、三角形型の行列因子・勾配 resultant・変曲接線を厳密検算する。
- [verify_quantum_fermat_obstruction.py](verify_quantum_fermat_obstruction.py) はねじれ指標の九元、中心拡大の共役類、二重固定軌跡の 81 組を別々に計算する。

### Clifford・Shamash・混合変形

- [verify_bidirectional_clifford.py](verify_bidirectional_clifford.py)
- [verify_clifford_central_norm_jets.py](verify_clifford_central_norm_jets.py)
- [verify_clifford_cover_trace_casimir.py](verify_clifford_cover_trace_casimir.py)
- [verify_clifford_curved_pbw_mc.py](verify_clifford_curved_pbw_mc.py)
- [verify_clifford_double_cover_mf.py](verify_clifford_double_cover_mf.py)
- [verify_clifford_explicit_shamash.py](verify_clifford_explicit_shamash.py)
- [verify_clifford_family_s3.py](verify_clifford_family_s3.py)
- [verify_clifford_fullnorm.py](verify_clifford_fullnorm.py)
- [verify_clifford_general_oneway.py](verify_clifford_general_oneway.py)
- [verify_clifford_hesse_theta.py](verify_clifford_hesse_theta.py)
- [verify_clifford_hesse_two_isogeny.py](verify_clifford_hesse_two_isogeny.py)
- [verify_clifford_isogeny_cubics.py](verify_clifford_isogeny_cubics.py)
- [verify_clifford_jet_transfer.py](verify_clifford_jet_transfer.py)
- [verify_clifford_jets.py](verify_clifford_jets.py)
- [verify_clifford_mixed_koszul_endpoints.py](verify_clifford_mixed_koszul_endpoints.py)
- [verify_clifford_mixed_koszul_frobenius.py](verify_clifford_mixed_koszul_frobenius.py)
- [verify_clifford_mixed_koszul_full_d3.py](verify_clifford_mixed_koszul_full_d3.py)
- [verify_clifford_mixed_shamash_first_middle.py](verify_clifford_mixed_shamash_first_middle.py)
- [verify_clifford_mixed_shamash_second_middle.py](verify_clifford_mixed_shamash_second_middle.py)
- [verify_clifford_mixed_shamash_third_middle.py](verify_clifford_mixed_shamash_third_middle.py)
- [verify_clifford_morse_scale.py](verify_clifford_morse_scale.py)
- [verify_clifford_picard_affine_bridge.py](verify_clifford_picard_affine_bridge.py)
- [verify_clifford_picard_linear_mf.py](verify_clifford_picard_linear_mf.py)
- [verify_clifford_rank_one.py](verify_clifford_rank_one.py)
- [verify_clifford_symmetric_discriminants.py](verify_clifford_symmetric_discriminants.py)
- [verify_hesse_probe_readout.py](verify_hesse_probe_readout.py)
- [verify_hesse_slice_transfer.py](verify_hesse_slice_transfer.py)
- [verify_interfactor_pbw.py](verify_interfactor_pbw.py)
- [verify_interfactor_residual_ks.py](verify_interfactor_residual_ks.py)
- [verify_multiblock_hesse_phase.py](verify_multiblock_hesse_phase.py)
- [verify_shamash_dimension_table.py](verify_shamash_dimension_table.py)

### Sklyanin・中心・PBW・比較

- [verify_center_hessian.py](verify_center_hessian.py)
- [verify_elliptic_center_obstruction.py](verify_elliptic_center_obstruction.py)
- [verify_generic_cubic_descent.py](verify_generic_cubic_descent.py)
- [verify_mixed_center_geometry.py](verify_mixed_center_geometry.py)
- [verify_mixed_central_direction.py](verify_mixed_central_direction.py)
- [verify_mixed_character_ext.py](verify_mixed_character_ext.py)
- [verify_mixed_commutative_candidate.py](verify_mixed_commutative_candidate.py)
- [verify_mixed_comparison_invariants.py](verify_mixed_comparison_invariants.py)
- [verify_mixed_curved_dual.py](verify_mixed_curved_dual.py)
- [verify_mixed_equivariant_coefficients.py](verify_mixed_equivariant_coefficients.py)
- [verify_mixed_fifth.py](verify_mixed_fifth.py)
- [verify_mixed_formal_kernel.py](verify_mixed_formal_kernel.py)
- [verify_mixed_invariant_pbw_dual.py](verify_mixed_invariant_pbw_dual.py)
- [verify_mixed_linear_bockstein.py](verify_mixed_linear_bockstein.py)
- [verify_mixed_linear_pbw.py](verify_mixed_linear_pbw.py)
- [verify_mixed_multiblock.py](verify_mixed_multiblock.py)
- [verify_mixed_pi_center.py](verify_mixed_pi_center.py)
- [verify_mixed_two_dimensional.py](verify_mixed_two_dimensional.py)
- [verify_mixed_two_dimensional_ext.py](verify_mixed_two_dimensional_ext.py)
- [verify_mixed_window_involution.py](verify_mixed_window_involution.py)
- [verify_multicentral_pbw.py](verify_multicentral_pbw.py)
- [verify_picard_obstruction.py](verify_picard_obstruction.py)
- [verify_two_center_restrictions.py](verify_two_center_restrictions.py)

### Jacobi・Hessian・回復・その他

- [verify_active_invariants.py](verify_active_invariants.py)
- [verify_active_sign.py](verify_active_sign.py)
- [verify_boundary_low_products.py](verify_boundary_low_products.py)
- [verify_complete_curved_transport.py](verify_complete_curved_transport.py)
- [verify_cubic_covariants.py](verify_cubic_covariants.py)
- [verify_elliptic_bockstein.py](verify_elliptic_bockstein.py)
- [verify_fivefold_plane_degree.py](verify_fivefold_plane_degree.py)
- [verify_fourth_potential.py](verify_fourth_potential.py)
- [verify_geometric_corrections.py](verify_geometric_corrections.py)
- [verify_jacobi_rank.py](verify_jacobi_rank.py)
- [verify_jacobi_vertex.py](verify_jacobi_vertex.py)
- [verify_multiblock_isogenous.py](verify_multiblock_isogenous.py)
- [verify_multiblock_point_line.py](verify_multiblock_point_line.py)
- [verify_multiblock_twists.py](verify_multiblock_twists.py)
- [verify_multicentral_pencil.py](verify_multicentral_pencil.py)
- [verify_point_poisson_obstruction.py](verify_point_poisson_obstruction.py)
- [verify_poisson_correction.py](verify_poisson_correction.py)
- [verify_rank_one_caustic.py](verify_rank_one_caustic.py)
- [verify_recovery_example.py](verify_recovery_example.py)
- [verify_three_object_window.py](verify_three_object_window.py)
- [verify_two_block_structure.py](verify_two_block_structure.py)
- [verify_veronese_representation.py](verify_veronese_representation.py)

## 証明に必要な入力・補助コード

- [data/harmonic_linear_products.json](data/harmonic_linear_products.json)
- [jacobi_rank_certificate.json](jacobi_rank_certificate.json)
- [jacobi_vertex_certificate.json](jacobi_vertex_certificate.json)
- [verify_binary_minor.cpp](verify_binary_minor.cpp)
