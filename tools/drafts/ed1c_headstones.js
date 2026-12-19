// ED1c headstone pilot (Art 2, Dec 18): a DRAFT set of headstones, not in the game. tools/showcase/film.py appends this
// file to js/area.js when FILM_PATCH points at it, so the same scene can be filmed with today's stones and with these.
// Refs looked at first ("pixel gravestone", "video game tombstone", OpenGameArt/itch graveyard sets, photos of old
// churchyards): what makes a stone read at 15x18-character scale is (1) a clear silhouette per kind (round top, cross,
// a tall slab that leans, a low marker), (2) a 1 px lit top edge and left edge against a darker right side, so it has
// thickness in 3/4 view, and (3) weather placed where water sits: moss on the tops and shoulders, a dark rain streak down
// the face, lichen spots, a sunk plinth. Our designs, our colours (art/palette.md stone greys); technique only from refs.
// Grid key: k outline, h lit, s stone, d shade, D deep shade/carving, m moss, M lit moss, l lichen, g grass tuft, e earth, E lit earth.
const HS_DRAFT=[
 [ // 0 round-topped slab on a plinth, a carved cross and two worn lines
  '................',
  '.....kkkkkk.....',
  '....khhhhssk....',
  '...khsMmsssdk...',
  '...khsmDsssdk...',
  '...khsDDDssdk...',
  '...khssDsssdk...',
  '...khsssssDdk...',
  '...khsDDDDsdk...',
  '...khssssssdk...',
  '...khsDDDssdk...',
  '...khlsssssdk...',
  '..kkkkkkkkkkkk..',
  '..kMmddddddDDk..',
  '..keEeeeeeeeek..',
  '...kkkkkkkkkk...'],
 [ // 1 a stone cross on a stepped base, moss on the arms
  '.......kkk......',
  '......khsdk.....',
  '......khsdk.....',
  '...kkkkhsdkkkk..',
  '...kMmhhssssdk..',
  '...khsssssDsdk..',
  '...kkkkhsdkkkk..',
  '......khsdk.....',
  '......khsdk.....',
  '......khDdk.....',
  '.....kkhsdkk....',
  '....khhhhhssk...',
  '...kkdddddddkk..',
  '...kdddddddDDk..',
  '...kmeeeeeEeek..',
  '....kkkkkkkkk...'],
 [ // 2 a tall square slab, leaning, cracked down the face, a corner knocked off (the lean is added when drawn)
  '...kkkkkkk......',
  '...khhhhhkk.....',
  '...khssDsdk.....',
  '...khssDsdk.....',
  '...khsDhsdk.....',
  '...khsDssdk.....',
  '...khssDsdk.....',
  '...khlsDhdk.....',
  '...khsssDdk.....',
  '...khsssDdk.....',
  '...khssssdk.....',
  '...kmssssdk.....',
  '..kkkkkkkkkkk...',
  '..keEeeeeeeek...',
  '..kgeeeeeeegk...',
  '...kkkkkkkkk....'],
 [ // 3 a small low marker, its lit top face showing (3/4 view), a worn plate, dead flowers
  '................',
  '................',
  '................',
  '................',
  '................',
  '................',
  '....kkkkkkkk....',
  '...khhhhhhhsk...',
  '...kMmhhhhssk...',
  '...kssssssssk...',
  '...ksDDDDDsdk...',
  '...kslssssddk...',
  '..kkkkkkkkkkkk..',
  '..keeeEeeeeeek..',
  '..kgeeeeeeeegk..',
  '...kkkkkkkkkk...']];
const HS_COL={k:'#0b0a0f',h:'#9a93a0',s:'#6b6470',d:'#4d4752',D:'#3a3343',m:'#4d6640',M:'#6a8a50',l:'#a8a48a',g:'#3e5434',e:'#3b3128',E:'#4e4132'};
function drawGrave(R,bx,by,r,tx,ty){
  const a=ah(tx,ty,70),b=ah(tx,ty,71),c=ah(tx,ty,72),k=r<0.3?0:r<0.55?1:r<0.8?2:3,G=HS_DRAFT[k];
  const lean=k===2?(a<0.5?-1:1):(a<0.15?-1:a>0.88?1:0); // the tall slab always leans; now and then another does too
  const jit=c<0.2?-1:c>0.8?1:0; // a pixel off the line now and then: set by hand, not by a ruler
  R(bx+2+jit,by+15,12,1,'rgba(0,0,0,0.35)');
  G.forEach((row,y)=>{const sh=(y<12?lean*(y<3?2:y<7?1:0):0)+jit;
    for(let x=0;x<16;x++){let ch=row[x];if(ch==='.')continue;
      if(k===2&&lean>0&&y<3&&x>=8)continue; // knocked-off corner on the side it leans to
      if((ch==='m'||ch==='M')&&b<0.25)ch=ch==='m'?'s':'h'; // not every stone has moss
      if(ch==='l'&&c<0.4)ch='s';
      R(bx+x+sh,by+y,1,1,HS_COL[ch])}});
  if(b>0.6&&k!==3){R(bx+9+(k===1?-1:0),by+4+(k===1?3:0),1,3,'#433d4a')} // a rain streak down the face
  if(c>0.85){R(bx+4,by+13,1,1,'#7a5a62');R(bx+6,by+13,1,1,'#8a6a4a');R(bx+5,by+12,1,1,'#4a5a3a')} // dead flowers left at the foot
}
