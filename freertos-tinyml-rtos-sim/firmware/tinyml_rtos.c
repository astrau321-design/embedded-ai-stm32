#include "tinyml_rtos.h"
static const int8_t W1[16][12]={{0}}; /* placeholder generated weights in full port */
static const int8_t W2[3][16]={{0}};
int tinyml_infer_int8(const float x[12]){float h[16]={0};int best=0;float bl=-1e30f;
 for(int i=0;i<16;i++){float s=0;for(int j=0;j<12;j++)s+=x[j]*W1[i][j]/127.0f;h[i]=s>0?s/12:0;}
 for(int i=0;i<3;i++){float s=0;for(int j=0;j<16;j++)s+=h[j]*W2[i][j]/127.0f;if(s>bl){bl=s;best=i;}}return best;}
