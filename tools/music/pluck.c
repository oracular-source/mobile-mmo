// A plucked string (Karplus-Strong, extended): a short burst runs round a loop as long as one cycle of the note, losing a
// little brightness each trip. Used for the lute, harp and dulcimer (tools/music/band.py).
#include <math.h>
#include <stdlib.h>
void pluck(float*out,int n,double sr,double f,double t60,double damp,double bright,double pos,unsigned seed){
  double P=sr/f, g=pow(10,-3.0/(f*t60)); // loss per trip so the note takes t60 s to fade
  double want=P-damp; int N=(int)floor(want-0.1); double fr=want-N; double C=(1-fr)/(1+fr); // allpass fills in the part of a sample
  if(N<2)N=2; double*d=calloc(N,sizeof(double)),*e=calloc(N,sizeof(double));
  double lp=0,m=0; int pk=(int)(pos*P); if(pk<1)pk=1;
  for(int k=0;k<3;k++)for(int i=0;i<N;i++){seed=seed*1103515245u+12345u;double r=((seed>>16)&0x7fff)/16384.0-1;
    double tri=i<pk?(double)i/pk:(double)(N-i)/(N-pk); // a finger-shaped pull plus a little scrape
    lp+=bright*((tri*2-1)*1.1+r*0.55-lp);e[i]=lp;}
  for(int i=0;i<N;i++)m+=e[i]; m/=N; for(int i=0;i<N;i++){int j=(i-pk+N)%N;d[i]=(e[i]-m)-0.55*(e[j]-m);}
  double xp=0,ax=0,ay=0;int p=0;
  for(int i=0;i<n;i++){double x=d[p];out[i]=x;double y=g*((1-damp)*x+damp*xp);xp=x;double a=C*y+ax-C*ay;ax=y;ay=a;d[p]=a;if(++p==N)p=0;}
  free(d);free(e);}
