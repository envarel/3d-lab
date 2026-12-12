#include "engine.cpp"
const int R=1536;
int main(){init();pose(0);int N=w.size();
vector<vector<float>> accum(4,vector<float>(N));
#pragma omp parallel for num_threads(4)
for(int j=0;j<64;j++){
 float z=(j+.5f)/32-1,r=sqrtf(1-z*z),a=j*2.39996323f;
 V d={cosf(a)*r,sinf(a)*r,z},h=norm(cross({0,0,1},d)),v=cross(d,h);
 vector<float> depths(R*R,-20);
 vector<V> p(N);
 for(int i=0;i<N;i++){V q=w[i].p-V{0,0,1.21f};p[i]={R*.5f+dot(q,h)*243,R*.5f+dot(q,v)*243,dot(q,d)};}
 for(Tri t:tris){
 V A=p[t.i],B=p[t.j],C=p[t.k];int x0=ceilf(min({A.x,B.x,C.x})),x1=max({A.x,B.x,C.x}),y0=ceilf(min({A.y,B.y,C.y})),y1=max({A.y,B.y,C.y});
 if(x1<x0||y1<y0||x0<0||y0<0||x1>=R||y1>=R)continue;
 B=B-A;C=C-A;float f=B.x*C.y-B.y*C.x;if(abs(f)<1e-8)continue;f=1/f;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float l=((x-A.x)*C.y-(y-A.y)*C.x)*f,m=((y-A.y)*B.x-(x-A.x)*B.y)*f;
 if(l>=0&&m>=0&&l+m<=1){float &q=depths[y*R+x];q=max(q,A.z+l*B.z+m*C.z);}
 }}
 auto &dst=accum[omp_get_thread_num()];
 for(int i=0;i<N;i++){
 V a=p[i];float c=abs(dot(w[i].n,d));int k=int(a.y+.5)*R+int(a.x+.5);
 if(k>=0&&k<R*R&&(depths[k]-a.z)*c<.0039f)dst[i]+=c*(.96f+.43f*d.z);
 }
}
ao.resize(N);
for(int i=0;i<N;i++)ao[i]=min(1.2f,.094f+.041f*(accum[0][i]+accum[1][i]+accum[2][i]+accum[3][i]));
for(int pass=0;pass<2;pass++){
 vector<float> val=ao,cnt(N,1);
 for(auto t:tris){float avg=(ao[t.i]+ao[t.j]+ao[t.k])/3;
 for(int k:{t.i,t.j,t.k}){val[k]+=avg;cnt[k]++;}}
 for(int i=0;i<N;i++)ao[i]=val[i]/cnt[i];
}
fwrite(ao.data(),4,N,fopen("ao","wb"));
}
