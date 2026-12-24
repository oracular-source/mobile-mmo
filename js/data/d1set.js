// D1PASS props: the empty shelves the js/data/d1p_*.js files put their pictures on (read by d1Prop in js/area.js).
const D1SET={},D1USE={},D1ALL=new Set();
// OLD3 (Art 1 DRAFT, Dec 24): the last code-drawn, black-lined props of the other areas as pictures, only with ?old3=1.
// O3USE['area/kind:opt'], ['area/kind'], ['kind:opt'] or ['kind'] = the names in D1SET it picks from (first match wins). Files: js/data/o3_*.js.
const O3USE={},OLD3=typeof location!=='undefined'&&/[?&]old3=1\b/.test(location.search);
