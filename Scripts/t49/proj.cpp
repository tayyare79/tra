// Orthographic z-buffer of the actual fitted panels, looking into -Y.
// build with clang++ -O3 -dynamiclib proj.cpp -o work/t49/proj.dylib
#include <algorithm>
#include <cmath>
#include <cstdint>
struct Point { float x,y,z; };
struct Quad { Point p[4]; uint8_t rgbm[4]; };
static_assert(sizeof(Quad)==52);
extern "C" void bake(const Quad* q,int count,int W,int H,float width,float height,float* depth,uint8_t* pixels,float* normals)
{
    for(int face=0;face<count;face++,q++){
        auto project=[&](int n){
            auto p=q->p[n];
            return Point{p.x*W/width-.5f,p.y,(1.f-p.z/height)*H-.5f};
        };
        for(int i=1;i<=2;i++){
            auto a=project(0),b=project(i),c=project(i+1);
            float x=b.x-a.x,z=b.z-a.z,u=c.x-a.x,v=c.z-a.z;
            float det=x*v-z*u;
            if(det<1.e-7f)continue;
            int left=std::max(0,(int)std::ceil(std::min({a.x,b.x,c.x})));
            int top=std::max(0,(int)std::ceil(std::min({a.z,b.z,c.z})));
            int right=std::min(W-1,(int)std::floor(std::max({a.x,b.x,c.x})));
            int bottom=std::min(H-1,(int)std::floor(std::max({a.z,b.z,c.z})));
            float nx=((c.y-a.y)*z-(b.y-a.y)*v)/det*(W/width);
            float nz=((b.y-a.y)*u-(c.y-a.y)*x)/det*(H/height);
            float inv=1.f/std::sqrt(1.f+nx*nx+nz*nz);
            for(int j=top;j<=bottom;j++)for(int k=left;k<=right;k++){
                float s=((k-a.x)*v-(j-a.z)*u)/det,t=((j-a.z)*x-(k-a.x)*z)/det;
                if(s<-.00001f||t<-.00001f||s+t>1.00001f)continue;
                float y=a.y+s*(b.y-a.y)+t*(c.y-a.y);
                int p=j*W+k;
                if(y<depth[p])continue;
                depth[p]=y;
                for(int m=0;m<4;m++)pixels[4*p+m]=q->rgbm[m];
                normals[2*p]=nx*inv;
                normals[2*p+1]=nz*inv;
            }
        }
    }
}
