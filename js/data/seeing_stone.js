// DATA ONLY: the wizard's Seeing Stone as drawn pixels (ORB1, owner picked take B, the eye in the stone, Dec 15; drafts in
// tools/orb_draft.py). One letter per pixel, colours in `pal`, '.' is clear. Made into pictures by js/frames.js (the stone
// beside the quest line, the wizard's window, the banner) and js/area.js (the big one on its stand in Town 1).
'use strict';
const SEEING_STONE={
  pal:{k:'#0b0a0f',W:'#f0fffc','1':'#9ceaf0','2':'#58b4d4','3':'#2f7cb0','4':'#1f5288','5':'#16325c',e:'#c8eef0',p:'#0b0a0f',r:'#9ceaf0'},
  // At rest, 15 x 15 with a 1 px margin that only the rays use.
  rest:[
    '...............',
    '.....kkkkk.....',
    '...kk22222kk...',
    '..k2WW222333k..',
    '..k2W4444433k..',
    '.k34eeWppee43k.',
    '.k4eeepppeee4k.',
    '.k34eepppee43k.',
    '.k33444444434k.',
    '.k33333333344k.',
    '..k333333444k..',
    '..k433344455k..',
    '...kk44455kk...',
    '.....kkkkk.....',
    '...............'],
  up:{'5':'4','4':'3','3':'2','2':'1','1':'W'}, // lit: every blue one shade up
  rays:[[7,0],[0,7],[14,7],[7,14],[1,1],[13,1],[1,13],[13,13]], // lit brightest: two shades up, with hard little rays
  // The big one on the stand, 12 x 12 at the world's own pixel size, its eye empty; the pupil (2 x 3) is drawn over it.
  big:[
    '....kkkk....',
    '..kk2222kk..',
    '.k2WW22233k.',
    '.k2W222333k.',
    'k2344444433k',
    'k34eeeeee43k',
    'k4eeeeeeee4k',
    'k34eeeeee43k',
    'k3344444444k',
    '.k33333444k.',
    '..kk4455kk..',
    '....kkkk....'],
  pupil:[5,5,2,3], // looking ahead: x, y, width, height in `big`; it can move 2 px either way
  look:{gap:[5,14],hold:[0.5,1.2],step:0.07} // seconds: between looks, each glance held, each pixel the pupil moves
};
