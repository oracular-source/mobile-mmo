// DATA ONLY. Portrait crops for the two top frames (UI1), set by the owner on the "Portrait crops" page (Dec 14).
// [x, y, n]: where the cut starts on the standing picture, and how many art pixels across it is: 12 = close (3x), 18 = wider (2x).
// Monsters are keyed by their picture (def.img). One not listed gets a guess (js/frames.js): the front end of a wide animal,
// the top middle of anything upright.
const PORTRAITS={kbat:[-1,-3,12],prior:[2,0,18],bellringer:[6,1,18],malrec:[15,2,18],boss1:[3,-2,18],gnaw:[30,1,18],ironshell:[16,0,18],bride:[2,-1,12],greyfang:[25,-1,18],acolyte:[4,9,18],rat:[-1,-4,18],beetle:[9,-1,12],dead:[3,0,12],trat:[-1,-4,18],crat:[-1,-4,18],skel:[2,-1,12],boar:[14,0,18],zealot:[9,-1,12],ashcaller:[10,6,12],chanter:[13,-1,12],mender:[10,0,12],summoner:[5,9,12],deacon:[6,0,12],wisp:[-4,-1,18],gwisp:[-2,0,18],cwisp:[-4,-2,18]};
// Your classes: x and y count from the middle 12 pixels of the body and the top row of the 18-tall picture, so the crop stays
// put in any armour.
const CLASS_PORTRAITS={druid:[0,-2,12],warrior:[0,-2,12],rogue:[0,-2,12],necro:[0,-2,12],cleric:[0,-2,12],enchanter:[0,-2,12],paladin:[0,-2,12],shadowknight:[-1,-2,12],wizard:[0,-2,12],magician:[0,-1,12],ranger:[0,-2,12],monk:[0,-1,12],shaman:[0,-2,12],bard:[0,-1,12]};
