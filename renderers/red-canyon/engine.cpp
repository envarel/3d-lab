#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
struct V{float x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 V operator*(V a)const{return{x*a.x,y*a.y,z*a.z};}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-b.y*a.z,a.z*b.x-a.x*b.z,a.x*b.y-b.x*a.y};}
V norm(V a){return a*(1.f/sqrtf(dot(a,a)+1e-26f));}
struct Mat{float a[4][4];V col(int n){return{a[0][n],a[1][n],a[2][n]};}};
struct Vert{V p,n;};struct Tri{int i,j,k;};
struct Obj{char name[32];int nv,nt;V c;};
vector<Vert> orig,w;
vector<Tri> tris;
vector<int> ids,first;vector<Obj> objs;
vector<float> ao;
vector<Mat> matrices;
int no;V origin,rightv,up,backv;float offset;
constexpr size_t frameCount = 900;
size_t matrixStride;
Mat *frameMatrices(int frame){
 if(frame < 0 || static_cast<size_t>(frame) >= frameCount)
     throw out_of_range("Invalid matrix frame");
 return matrices.data() + static_cast<size_t>(frame) * matrixStride;
}
void init(){
 FILE *f=fopen("model","rb");if(!f || fread(&no,4,1,f)!=1 || no<0 || no>INT_MAX-2)
     throw runtime_error("Invalid model object count");
 matrixStride=static_cast<size_t>(no)+2;
 if(matrixStride>matrices.max_size()/frameCount)
     throw length_error("Matrix buffer too large");
 for(int i=0;i<no;i++){
 Obj o;fread(&o,sizeof o,1,f);objs.push_back(o);int s=orig.size(),t=tris.size();first.push_back(s);orig.resize(s+o.nv);tris.resize(t+o.nt);ids.resize(t+o.nt,i);
 fread(orig.data()+s,sizeof(Vert),o.nv,f);fread(tris.data()+t,sizeof(Tri),o.nt,f);
 for(int j=t;j<tris.size();j++){Tri &a=tris[j];a.i+=s;a.j+=s;a.k+=s;}
 }
 fclose(f);w.resize(orig.size());matrices.resize(matrixStride*frameCount);f=fopen("frames","rb");fread(matrices.data(),sizeof(Mat),matrices.size(),f);fclose(f);
 fprintf(stderr,"%ld %ld\n",w.size(),tris.size());
}
void pose(int frame){
 Mat *m=frameMatrices(frame);
 V O=m[0].col(3);offset=O.x;origin=m[1].col(3)-O;rightv=m[1].col(0);up=m[1].col(1);backv=m[1].col(2);
 #pragma omp parallel for schedule(dynamic,4)
 for(int i=0;i<no;i++){
 Mat a=m[i+2];V p=a.col(3)-O,x=a.col(0),y=a.col(1),z=a.col(2);
 V u=x*(1/dot(x,x)),v=y*(1/dot(y,y)),b=z*(1/dot(z,z));
 for(int j=first[i];j<first[i]+objs[i].nv;j++){
 V s=orig[j].p,n=orig[j].n;
 w[j]={p+x*s.x+y*s.y+z*s.z,norm(u*n.x+v*n.y+b*n.z)};
 }}
}
float sat(float x){return min(1.f,max(0.f,x));}
float sq(float x){return x*x;}
