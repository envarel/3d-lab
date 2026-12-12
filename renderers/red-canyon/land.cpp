struct LV{V p,n;float a;};
struct LT{int i,j,k,m;};
struct LM{int type;V c;};
struct Mesh{vector<LV>v;vector<LT>t;};
struct Chunk {int a,b,c,d;V mid;float rad;};
vector<Chunk> chunks;
vector<LM> lm;
vector<LV> land;
vector<LT> faces;
vector<V> pp;
unsigned char images[3][2048*2048*3];
constexpr int ns=16384,nh=4096;
constexpr size_t sunmapPixels=static_cast<size_t>(ns)*nh;
static_assert(sunmapPixels <= INT_MAX, "Shadow map offsets must fit signed pixel indices");
vector<float> sunmap;
V sunuv(V a){return {(a.x+1.448f*a.z+232)*60,(a.y+.5345f*a.z+15)*60,a.z};}
void mapshadow(V a,V b,V c){
 a=sunuv(a);b=sunuv(b);c=sunuv(c);
 int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(ns-1,int(max({a.x,b.x,c.x}))),y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(nh-1,int(max({a.y,b.y,c.y})));
 if(x0>x1||y0>y1||x1-x0>1150||y1-y0>1140)return;
 b=b-a;c=c-a;float det=b.x*c.y-b.y*c.x;if(abs(det)<.00001f)return;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float u=((x-a.x)*c.y-(y-a.y)*c.x)/det,v=((y-a.y)*b.x-(x-a.x)*b.y)/det;
 if(u>=0&&v>=0&&u+v<=1)sunmap[y*ns+x]=max(sunmap[y*ns+x],a.z+b.z*u+c.z*v);
 }}
float lit(V q){
 V p=sunuv(q);int x=p.x,y=p.y;if(x<2||x>=ns-2||y<2||y>=nh-2)return 1;
 float z=p.z+.045f;float *d=sunmap.data()+y*ns+x;
 return .25f*((d[0]<z)+(d[1]<z)+(d[ns]<z)+(d[ns+1]<z));}
void landscape(){
 FILE *cam=fopen("cams","rb");for(int f=0;f<780;f++)fread(&frameMatrices(f)[1],64,1,cam);fclose(cam);
 int ii=0;for(auto file:{"rocky_trail_02","rock_face_03","rock_boulder_dry"})fread(images[ii++],1,sizeof images[0],fopen(file,"rb"));
 vector<Mesh> meshes;
 FILE*f=fopen("land","rb");int k;
 while(fread(&k,4,1,f)){
 if(k<0){
 int n,t,m;fread(&n,4,1,f);fread(&t,4,1,f);fread(&m,4,1,f);
 int j=lm.size();lm.resize(j+m);fread(lm.data()+j,sizeof(LM),m,f);
 meshes.emplace_back();Mesh&b=meshes.back();b.v.resize(n);b.t.resize(t);
 fread(b.v.data(),sizeof(LV),n,f);fread(b.t.data(),sizeof(LT),t,f);
 for(auto &tri:b.t)tri.m+=j;
 continue;}
 Mat a;fread(&a,64,1,f);auto&b=meshes[k];
 V x=a.col(0),y=a.col(1),z=a.col(2),o=a.col(3);
 V u=x*(1/dot(x,x)),v=y*(1/dot(y,y)),w=z*(1/dot(z,z));
 int j=land.size(),l=faces.size();
 for(auto q:b.v)land.push_back({o+x*q.p.x+y*q.p.y+z*q.p.z,norm(u*q.n.x+v*q.n.y+w*q.n.z),q.a});
 for(auto t:b.t)faces.push_back({t.i+j,t.j+j,t.k+j,t.m});
 for(int a=l;a<faces.size();a+=1024){
 V lo{1e4,1e4,1e4},hi=lo*-1;int mn=INT_MAX,mx=0;
 int end=min((int)faces.size(),a+1024);
 for(int i=a;i<end;i++){
 auto t=faces[i];
 for(int h:{t.i,t.j,t.k}){
 mn=min(mn,h);mx=max(mx,h);V r=land[h].p;
 lo={min(lo.x,r.x),min(lo.y,r.y),min(lo.z,r.z)};hi={max(hi.x,r.x),max(hi.y,r.y),max(hi.z,r.z)};
 }}
 chunks.push_back({a,end,mn,mx,(lo+hi)*.5f,sqrtf(dot(hi-lo,hi-lo))*.5f});}
 }
 fclose(f);pp.resize(land.size());sunmap.resize(sunmapPixels,-100);
 for(auto t:faces)mapshadow(land[t.i].p,land[t.j].p,land[t.k].p);
 fprintf(stderr,"Landscape %zu %zu\n",land.size(),faces.size());
}
V off;
void projectLand(int frame){
 off=frameMatrices(frame)[0].col(3);
 for(auto c:chunks){
 V r=c.mid-(off+origin);float z=-dot(r,backv);
 if(z+c.rad<=0||abs(dot(r,rightv))>.42f*z+1.095f*c.rad||abs(dot(r,up))>.24f*z+1.04f*c.rad)continue;
 for(int j=c.c;j<=c.d;j++){
 V d=land[j].p-(off+origin);
 float k=focal/-dot(d,backv);
 pp[j]={W*.5f+dot(d,rightv)*k-.5f,H*.5f-dot(d,up)*k-.5f,k};
 }
 for(int i=c.a;i<c.b;i++){
 auto t=faces[i];V a=pp[t.i],b=pp[t.j],cc=pp[t.k];
 if(a.z<=0||b.z<=0||cc.z<=0||min({a.x,b.x,cc.x})>W||max({a.x,b.x,cc.x})<0)continue;
 int lo=max(0,int(min({a.y,b.y,cc.y}))/band),hi=min(H/band-1,int(max({a.y,b.y,cc.y}))/band);
 for(int j=lo;j<=hi;j++)batches[j].push_back(~i);
 }}
}
V ground(Pixel q,V d){
 auto t=faces[~q.id];auto m=lm[t.m];
 float u=q.u*pp[t.j].z/q.depth,v=q.v*pp[t.k].z/q.depth,a=1-u-v;
 auto A=land[t.i],B=land[t.j],C=land[t.k];
 V n=norm(A.n*a+B.n*u+C.n*v),pos=origin+d*(focal/q.depth),p=pos+off;
 float att=A.a*a+B.a*u+C.a*v;
 float l=dot(n,{-0.787f,-.29f,.544f});
 float distance=focal/q.depth;
 if(m.type){
 float scale=m.type==1?.23f:m.type==2?.24f:.66f;
 float i=p.x*scale,j=p.y*scale;
 if(abs(n.z)<.68f){if(abs(n.x)>abs(n.y))i=j;j=p.z*(m.type==2?.34f:scale);}
 int x=int(1048576+i*2048)&2047,y=int(1048576-j*2048)&2047;
 auto raw=images[m.type-1]+3*(x+y*2048);
 V base={sq(raw[0]/255.f),sq(raw[1]/255.f),sq(raw[2]/255.f)};
 V tint=m.type==1?V{1.18f,1.07f,.94f}:m.type==2?V{1.29f,.86f,.61f}:V{.68f,.54f,.435f};
 m.c=base*tint*(1-.42f*att)*(.94f+.105f*gn(p.x*.74,p.y*.74));
 }else l=abs(l)*.86f;
 float shadowCoef=shadow(pos);float sun=sat(l)*lit(p)*shadowCoef;
 V col=m.c*(V{.33,.337,.389}*(.8f+.32f*n.z)+V{1.36,1.11,.86}*sun);
 col=col*(.69f+.31f*shadowCoef); if(pos.z<.1)col=col*(1-.4f*gauss(sq(pos.x*.46)+sq(pos.y*.96)+sq(pos.z*2)));
 return mix(col,{.437,.47,.52},.84f*sat((distance-12)*.0057f));
}
