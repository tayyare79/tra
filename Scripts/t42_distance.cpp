// Input: impact points followed by paths and world transforms of visible triangle lists.
// Grid the queries (not the meshes). The answer is an exact point/triangle distance.
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>
#include <vector>
using namespace std;
struct V {
 double x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(double k)const{return {x*k,y*k,z*k};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double norm2()const{return dot(*this);}
};
istream& operator>>(istream& in,V& v){return in>>v.x>>v.y>>v.z;}
double edge(V p,V a,V b){
 V u=b-a;
 return (p-a-u*clamp((p-a).dot(u)/max(u.norm2(),1e-18),0.,1.)).norm2();
}
double distance2(V p,V a,V b,V c){
 V n=(b-a).cross(c-a);
 if(n.norm2()>1e-16 && n.dot((b-a).cross(p-a))>=0 && n.dot((c-b).cross(p-b))>=0 && n.dot((a-c).cross(p-c))>=0){
  double d=n.dot(p-a);
  return d*d/n.norm2();
 }
 return min({edge(p,a,b),edge(p,b,c),edge(p,c,a)});
}
struct Query { V p; double d=1e10; string nearest="-"; };
vector<int> cells[130][760];
int ix(double x){return clamp(int((x+2500)/100),0,129);}
int iy(double y){return clamp(int((y+68000)/100),0,759);}
int main(){
 int n;
 if(!(cin>>n))return 1;
 vector<Query> hits(n);
 for(int i=0;i<n;i++){
  V& p=hits[i].p;cin>>p;
  cells[ix(p.x)][iy(p.y)].push_back(i);
 }
 V t,q,s;
 double w;
 string path,prev,mesh;
 vector<float> vertices;
 while(cin>>mesh>>quoted(path)>>t>>q>>w>>s){
  if(prev!=path){
   ifstream f(path,ios::binary|ios::ate);
   if(!f || f.tellg()<=0 || f.tellg()%36)return 2;
   vertices.resize(f.tellg()/4);
   f.seekg(0);f.read((char*)vertices.data(),vertices.size()*4);
   if(!f)return 3;
   prev=path;
  }
  auto pos=[&](int i){
   V p{vertices[i]*s.x,vertices[i+1]*s.y,vertices[i+2]*s.z};
   return t+p+q.cross(q.cross(p)+p*w)*2;
  };
  for(int k=0;k<int(vertices.size());k+=9){
   V a=pos(k),b=pos(k+3),c=pos(k+6);
   const double lo=min({a.z,b.z,c.z}),hi=max({a.z,b.z,c.z});
   // A flat walking surface or grass cannot explain a collision.
   // Include the exposed vertical face of the quay down to the water.
   if(lo>185 || (hi<24 && !(lo<-20 && hi>=12)))continue;
   double x=min({a.x,b.x,c.x})-100,X=max({a.x,b.x,c.x})+100;
   double y=min({a.y,b.y,c.y})-100,Y=max({a.y,b.y,c.y})+100;
   if(X<-2400 || x>9500 || Y<-67900 || y>7000)continue;
   for(int i=ix(x);i<=ix(X);i++)for(int j=iy(y);j<=iy(Y);j++)
    for(int id:cells[i][j]){
     auto& h=hits[id];
     if(h.p.x<x || h.p.x>X || h.p.y<y || h.p.y>Y)continue;
     double d=distance2(h.p,a,b,c);
     if(d<h.d){h.d=d;h.nearest=mesh;}
    }
  }
 }
 for(auto& h:hits)cout<<sqrt(h.d)<<' '<<h.nearest<<'\n';
}
