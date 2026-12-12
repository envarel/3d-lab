#include "engine.cpp"
const int W=3840,H=2160,band=48;
const float focal=W*43.f/36;
vector<V> p;
vector<int> batches[H/band];
unsigned char out[H/2][W/2][3];
V white={1,1,1},rd={.69,.008,.011},ivory={.78,.78,.75};
struct Surface{V c;float metal,gloss,coat,emit;bool glass; int type;};
vector<Surface> mats;
struct UV{float x,y;};vector<UV> uv;unsigned char tex[4500*1050*3];
void setup(){
 init();uv.resize(w.size());fread(uv.data(),8,uv.size(),fopen("uv","rb"));fread(tex,1,sizeof tex,fopen("livery","rb"));ao.resize(w.size());p.resize(w.size());fread(ao.data(),4,w.size(),fopen("ao","rb"));
 for(auto &o:objs){
 string s=o.name;Surface m={o.c,.1,.24,0,0,false};
 if(s=="No22")m={o.c,.24,.81,.75,0,false,1};
 if(s=="Velocity blue"||s=="Signal vermilion"||s=="Ice white"||s=="DSSV anodised")m={o.c,.36,.68,.56};
 if(s=="Carbon composite"||s=="Graphite"||s=="Gunmetal")m={o.c,.47,.52,.4};
 if(s=="Smoked polycarbonate")m={o.c,.5,.89,.6};
 if(s=="Steel"||s=="Brushed Al")m={o.c,.81,.65,.54};
 if(s=="Running light"||s=="Instruments"||s=="Tail lamp")m={o.c,0,0,0,2.1};
 if(s=="Sandstone"||s=="Shale"||s=="Sage")m.type=2;
 if(s=="Vulcanised rubber"||s=="Lugs")m={o.c,.03,.215,.16,0,false,3};
 mats.push_back(m);
 }}
float repeat(float t,float w){return t-w*floorf(t/w+.5f);}
float stripe(float x,float halfw,float blur){return sat(.5f+(halfw-abs(x))/blur);}
V mix(V a,V b,float k){return a+(b-a)*k;}
float gauss(float x){float f=1+x*.125f;f*=f;f*=f;return 1/(f*f);}
float noise(int x,int y){unsigned k=(unsigned)x*2747636419u+y*3925163u;k=(k^(k>>16))*2654435769u;k=(k^(k>>16))*2654435769u;return ((k&65535)-32753.f)/32768;}
float gn(float x,float y){
 int a=floorf(x),b=floorf(y);float i=x-a,j=y-b;
 return (noise(a,b)*(1-i)+noise(a+1,b)*i)*(1-j)+(noise(a,b+1)*(1-i)+noise(a+1,b+1)*i)*j;
}
float loads[781][12];
unsigned char trail[2048*2048*3],sky[2048*1024*3];
struct Puff {float x,y,z,r,a,b;};
vector<Puff> clouds[H/band];
float opacity[H/4][W/4];
void particles(int f){
 for(auto &v:clouds)v.clear();
 memset(opacity,0,sizeof opacity);
 auto *cur=loads[f];
 for(int j=f;j>=max(0,f-76);j-=1){
 float t=(f-j)/60.f;
 auto *r=loads[j];if(cur[0]-r[0]>16)break;
 for(int k=0;k<4;k++){
 float weight=sat(r[5+2*k]/12500.f)*sat(r[3]/12.f);
 if(weight<.01)continue;
 float a=noise(j,k),b=noise(k,j+42);
 V pt=frameMatrices(j)[0].col(0)*(k<2?-1.46f:1.5f)+frameMatrices(j)[0].col(1)*(k%2?.935f:-.935f);
 pt=pt+V{cur[0]-r[0]+.16f+t*(1.55f+.8f*b),r[1]-cur[1]+t*(1.8f*a+(k%2?.8f:-.8f)),r[4+2*k]-cur[2]+.07f+t*(1.23f+.72f*b)}-origin;
 float z=-dot(pt,backv);if(z<2)continue;
 float sc=focal/z,rad=(.21f+t*(1.05f+.48f*a))*sc;
 Puff p={W*.5f+dot(pt,rightv)*sc,H*.5f-dot(pt,up)*sc,z,rad,weight*(k<2?.32f:.51f)*(.95f+.32f*b)*sq(1-.76f*t),a*15};
 for(int i=max(0,int((p.y-rad)/band));i<=min(H/band-1,int((p.y+rad)/band));i++)clouds[i].push_back(p);
 }}
}

V bg(V d){
 d=norm(d);
 int i=int(2048*(.69f+atan2f(d.x,d.y)*.159155f))&2047,j=min(1023,max(0,int(485-asin(d.z)*326)));
 auto p=sky+3*(i+j*2048);
 V a=V{sq(p[0]/255.f),sq(p[1]/255.f),sq(p[2]/255.f)}*.86f;
 return mix(a,{.54,.41,.31},.36f*sat(1-abs(d.z)*3));}
const int S=1536;float depth[S*S];
V projS(V v){return {S*.5f+(v.x+1.448f*v.z)*151,S*.5f+(v.y+.5345f*v.z)*151,v.z};}
void shadows(){
 fill(depth,depth+S*S,-10.f);
 for(int i=0;i<tris.size();i++){
 if(mats[ids[i]].type==2)continue;
 if(mats[ids[i]].type==2)continue;auto t=tris[i];V A=projS(w[t.i].p),B=projS(w[t.j].p),C=projS(w[t.k].p);
 int x0=max(0,int(ceilf(min({A.x,B.x,C.x})))),x1=min(S-1,int(max({A.x,B.x,C.x}))),y0=max(0,int(ceilf(min({A.y,B.y,C.y})))),y1=min(S-1,int(max({A.y,B.y,C.y})));
 if(x0>x1||y0>y1)continue;
 B=B-A;C=C-A;float det=B.x*C.y-B.y*C.x;if(abs(det)<1e-6)continue;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float u=((x-A.x)*C.y-(y-A.y)*C.x)/det,v=((y-A.y)*B.x-(x-A.x)*B.y)/det;
 if(u>=0&&v>=0&&u+v<=1)depth[y*S+x]=max(depth[y*S+x],A.z+B.z*u+C.z*v);
 }}}
float shadow(V q){
 V a=projS(q);int x=a.x,y=a.y;if(x<4||x>S-5||y<4||y>S-5)return 1;
 auto p=depth+y*S+x;float z=q.z+.008;
 return .18f+.164f*((p[0]<z)+(p[3]<z)+(p[-3]<z)+(p[3*S]<z)+(p[-3*S]<z));
}
float panel(V r,V C,V U,V Vv,float a,float b,float bl){
 float z=dot(r,C);if(z<.22)return 0;
 float u=abs(dot(r,U))/z,v=abs(dot(r,Vv))/z;
 return sat(.5f+(a-u)/bl)*sat(.5f+(b-v)/bl);}
float soft(V r,V l,float a,float b,float blur){
 V u=norm(cross(l,{0,0,1}));return panel(r,l,u,cross(l,u),a,b,blur);}
V light(Surface m,V n,V view,float occ,V xyz){
 n=norm(n);view=norm(view);float f=dot(n,view);if(f<0){n=n*-1;f=-f;}
 V r=n*(2*f)-view;
 V l=norm(V{-2,-3,4}-xyz),h=norm(V{1.5,2.2,2.8}-xyz);
 float g=m.gloss,b=.053f+(1-g)*.54f;
 float diffuser=.29f+.22f*n.z+.66f*sat(dot(l,n))+.52f*sat(dot(h,n))+.16f*sat(-n.y)+.28f*sat(n.y);
 float fres=sq(sq(1-f))*(1-f);
 float refl=soft(r,l,.48,.082,b)*4.5+soft(r,h,.39,.09,b)*6.1+soft(r,norm(V{1,-2,3}-xyz),.45,.063,b)*2.2;
 refl+=panel(r,{0,0,1},{1,0,0},{0,1,0},.92,.13,b)*2.4;
 refl+=.37f*sat(r.z+.26f)+.49f*gauss(sq((r.z-.13f)/.19f))+.1f;
 V spec=white*((.039f+.044f*m.coat)*(1-m.metal)+.34f*fres)+m.c*m.metal;
 V base=m.c*(diffuser*(1-.55f*m.metal)*occ+m.emit);
 return base+spec*((g*g+.055f)*refl*(.16f+.84f*occ));
}
float tone(float c){return sqrtf(sat((c*(1.43f*c+.11f))/(c*(1.29f*c+.57f)+.143f)));}
struct Pixel{int id;float depth,u,v;};
#include "land.cpp"
struct Flow{float x,y,z;};
Flow flow[1080][1920];
unsigned char motion[1080][1920][3];
void blur(){
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<1080;y++)for(int x=0;x<1920;x++){
 auto v=flow[y][x];
 int n=min(10,int((abs(v.x)+abs(v.y))*.6f));
 int rgb[3]={},sum=0;
 for(int i=-n;i<=n;i++){
 float k=i/(2.f*n+1);
 int u=min(1919,max(0,int(x+.5f+v.x*k))),j=min(1079,max(0,int(y+.5f+v.y*k)));
 if(abs(flow[j][u].z-v.z)>.078f*v.z)continue;
 for(int b=0;b<3;b++)rgb[b]+=out[j][u][b];
 sum++;
 }
 for(int b=0;b<3;b++)motion[y][x][b]=(rgb[b]+sum/2)/max(sum,1);
 }}
void draw(int frame){
 pose(frame); particles(frame);shadows();
 #pragma omp parallel for
 for(int j=0;j<w.size();j++){
 V d=w[j].p-origin;
 float k=focal/-dot(d,backv);
 p[j]={W*.5f+dot(d,rightv)*k-.5f,H*.5f-dot(d,up)*k-.5f,k};
 }
 for(auto &b:batches)b.clear();projectLand(frame);
 for(int i=0;i<tris.size();i++){
 if(mats[ids[i]].type==2)continue;auto t=tris[i];V A=p[t.i],B=p[t.j],C=p[t.k];
 int lo=ceilf(min({A.y,B.y,C.y})),hi=max({A.y,B.y,C.y});
 if(lo>hi||A.z<=0||B.z<=0||C.z<=0)continue;
 for(int j=max(0,lo/band);j<=min(H/band-1,hi/band);j++)batches[j].push_back(i);
 }
 #pragma omp parallel for schedule(dynamic,1)
 for(int bi=0;bi<H/band;bi++){
 int start=bi*band;
 vector<Pixel> z(W*band),glass(W*band);
 for(int id:batches[bi]){
 V A,B,C;if(id<0){auto t=faces[~id];A=pp[t.i];B=pp[t.j];C=pp[t.k];}else{auto t=tris[id];A=p[t.i];B=p[t.j];C=p[t.k];}
 int x0=max(0,int(ceilf(min({A.x,B.x,C.x})))),x1=min(W-1,int(max({A.x,B.x,C.x}))),y0=max(start,int(ceilf(min({A.y,B.y,C.y})))),y1=min(start+band-1,int(max({A.y,B.y,C.y})));
 if(x1<x0||y1<y0)continue;
 B=B-A;C=C-A;float det=B.x*C.y-B.y*C.x;if(abs(det)<1e-6)continue;
 float inv=1/det;Pixel *buf=id>=0&&mats[ids[id]].glass?glass.data():z.data();
 for(int y=y0;y<=y1;y++){
 float u=((x0-A.x)*C.y-(y-A.y)*C.x)*inv,v=((y-A.y)*B.x-(x0-A.x)*B.y)*inv;
 Pixel *q=buf+(y-start)*W+x0;
 for(int x=x0;x<=x1;x++,q++,u+=C.y*inv,v-=B.y*inv){
 if(u>=-.00001f&&v>=-.00001f&&u+v<=1.00001f){
 float k=A.z+B.z*u+C.z*v;
 if(q->depth<k)*q={id,k,u,v};
 }}}
 }
 for(auto c:clouds[bi]){
 int x0=max(0,int((c.x-c.r)*.25f)),x1=min(W/4-1,int((c.x+c.r)*.25f));
 for(int y=start/4;y<(start+band)/4;y++){
 float dy=(4*y-c.y)/c.r;
 if(abs(dy)>=1)continue;
 for(int x=x0;x<=x1;x++){
 float dx=(4*x-c.x)/c.r,r=1-dx*dx-dy*dy;if(r<0)continue;
 float dep=z[(4*y-start)*W+4*x].depth;
 float visible=dep?sat((focal/dep-c.z)*2.4f+.67f):1;
 opacity[y][x]+=c.a*r*r*visible*(.92f+.57f*gn(4*dx+c.b,4*dy)+.28f*gn(11*dx,11*dy+c.b));
 }}}
 auto shade=[&](Pixel q,V d){
 if(q.id<0)return ground(q,d);Tri t=tris[q.id];float u=q.u,v=q.v,a=1-u-v;
 V n=w[t.i].n*a+w[t.j].n*u+w[t.k].n*v;
 Surface m=mats[ids[q.id]];V pos=origin+d*(focal/q.depth);
 if(m.type==1){
 int x=min(4499,max(0,int(4500*(uv[t.i].x*a+uv[t.j].x*u+uv[t.k].x*v))));
 int y=min(1049,max(0,int(1050*(1-uv[t.i].y*a-uv[t.j].y*u-uv[t.k].y*v))));
 unsigned char *s=tex+3*(x+y*4500);m.c={sq(s[0]/255.f),sq(s[1]/255.f),sq(s[2]/255.f)};
 }
 float sh=shadow(pos);
 if(m.type==2){
 float x=pos.x+offset,y=pos.y+frameMatrices(frame)[0].col(3).y;

 int i=int(65536+x*450)&2047,j=int(65536-y*450)&2047;
 auto p=trail+3*(j*2048+i);
 V dirt={sq(p[0]/255.f),sq(p[1]/255.f),sq(p[2]/255.f)};
 float k=1.22f+.22f*gn(x*1.21f,y*1.21f)+.21f*gn(x*32,y*32);
 float l=.38f+.94f*sat(n.z*.83f-.39f*n.x-.41f*n.y);
 if(m.c.x>.32f)m.c=dirt*V{1.01f,1.18f,1.38f};
 return mix(m.c*(k*l*sh),{.54,.398,.29},.68f*sat((focal/q.depth-14)*.054f));}
 float occ=ao[t.i]*a+ao[t.j]*u+ao[t.k]*v;
 V col=light(m,n,d*-1,.21f+.87f*occ,pos);
 if(!m.emit)col=col*(.78f+.27f*sh)*V{1.09f,1,.92f};
 return col;
 };
 for(int y=start;y<start+band;y+=2)for(int x=0;x<W;x+=2){
 V d=rightv*((x+1-W/2)/focal)+up*((H/2-y-1)/focal)-backv;
 int k=(y-start)*W+x;V c{};
 if(z[k].id==z[k+1].id&&z[k].id==z[k+W].id&&z[k].id==z[k+W+1].id&&!glass[k].depth){
 c=z[k].depth?shade(z[k],d):bg(d);
 }else{
 for(int i:{k,k+1,k+W,k+W+1}){
 V s=z[i].depth?shade(z[i],d):bg(d);
 if(glass[i].depth>z[i].depth)s=s*V{.47,.51,.56}+shade(glass[i],d)*.56;
 c=c+s*.25f;
 }}
  Flow mv{};
 if(z[k].depth>0){
 int i=z[k].id<0?324:ids[z[k].id];Mat *m=frameMatrices(frame);
 Mat a=m[i+2],*prev=frame ? frameMatrices(frame-1) : m,b=prev[i+2];
 V relative=d*(focal/z[k].depth)+m[1].col(3)-a.col(3),p0=b.col(3)-prev[1].col(3);
 for(int j=0;j<3;j++){V axis=a.col(j);p0=p0+b.col(j)*(dot(relative,axis)/max(1.e-9f,dot(axis,axis)));}
 float proj=focal/max(.01f,-dot(p0,prev[1].col(2)));
 mv={.163f*(dot(p0,prev[1].col(0))*proj+W/2-x-1),.163f*(-dot(p0,prev[1].col(1))*proj+H/2-y-1),z[k].depth};
 }
 flow[y/2][x/2]=mv;
float fog=opacity[y/4][x/4];c=mix(c,{.67,.44,.26},fog/(1+fog));auto *a=out[y/2][x/2];a[0]=255*tone(c.x);a[1]=255*tone(c.y);a[2]=255*tone(c.z);
 }
 }}
int main(int argc,char**argv){setup();landscape();fread(loads,1,sizeof loads,fopen("loads","rb"));fread(trail,1,sizeof trail,fopen("rocky_trail_02","rb"));fread(sky,1,sizeof sky,fopen("sky","rb"));for(int i=atoi(argv[1]);i<atoi(argv[2]);i+=argc>3?atoi(argv[3]):1){
 double t=omp_get_wtime();draw(i);blur();fwrite(motion,1,sizeof out,stdout);fprintf(stderr,"%d %.3f\n",i,omp_get_wtime()-t);
 }}
