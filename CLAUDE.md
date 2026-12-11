# suiryoku（地図の澱 弐：水力発電所マップ）
Leaflet。タブ（データ種別）：E 既設、F FIT、D ダム、M 未利用落差、N 第5次の未開発地点、R 中小水力の候補区間、V 都道府県の未開発水力。
- 種別を足すときは index.html の DS / MK / LL / sort / POS / pfOf / pop / KWI / pass / mk / on() / cols / dotc / zoomend / Promise.all / stats / NMI・KWS（並べ替えボタン）をそろえて足す（N を足したときの差分が参考）。
- 自然公園：全国表示は `data/parks.json`（粗い）、ズーム9以上で `data/parks/<lat>_<lon>.json`（1度タイル、約20m）を見えている範囲だけ読む。作り方 `scripts/31_parks_tiles.py`。
- 第5次の未開発地点 `data/dai5.json`：元データに座標がなく住所と水系だけ（詳しい位置は報告書の手書き図面）。2000年の市町村（N03-2000）の代表点に置いている（`scripts/30_dai5ji_geocode.py`）。
- 答え合わせ `torishiro/`：標高（z9→約490m格子）と平年値雨量から D8 で流れをつなぎ、ρgQΔh を足した理論値と、エネ庁の包蔵水力を比較（`scripts/20〜23_*`、pysheds 使用、メモリ約6GBで足りるよう半分の解像度）。
- 吹き出しは横長・コンパクトに（ダムで縦に伸びすぎない）。検索欄の例は「東京電力」など一般の事業者名にする。
- 公開版のみ。業務用の非公開版とは分けている。
共通のルールは unnameable-lab.github.io の CLAUDE.md を参照。
